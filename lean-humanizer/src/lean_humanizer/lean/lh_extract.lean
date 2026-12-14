/-
lean-humanizer goal-state extractor (Brett Goodwin). Pattern after leanprover-community/repl:
elaborate the file once with info trees enabled, then emit, as JSON lines,
  {"kind":"tactic", start/end positions, syntax kind, goalsBefore, goalsAfter}
  {"kind":"message", severity, position, text}
Usage: lean --run lh_extract.lean <file.lean>
-/
import Lean
open Lean Elab

partial def collect (ctx? : Option ContextInfo) (t : InfoTree)
    (acc : Array (ContextInfo × TacticInfo)) : Array (ContextInfo × TacticInfo) :=
  match t with
  | .context c t => collect (c.mergeIntoOuter? ctx?) t acc
  | .node i ts =>
    let acc := match ctx?, i with
      | some c, .ofTacticInfo ti =>
        match ti.stx.getHeadInfo with
        | .original .. => acc.push (c, ti)
        | _ => acc
      | _, _ => acc
    ts.foldl (fun a t => collect ctx? t a) acc
  | .hole _ => acc

def ppGoals (ctx : ContextInfo) (mctx : MetavarContext) (gs : List MVarId) : IO (List String) :=
  ({ ctx with mctx := mctx }).runMetaM {} (gs.mapM fun g => do return toString (← Meta.ppGoal g))

def posJson (fm : FileMap) (p : String.Pos.Raw) : Json :=
  let q := fm.toPosition p
  Json.mkObj [("line", q.line), ("col", q.column)]

/-- `StateT Environment IO` is enough to run `Lean.collectAxioms`, the same function `#print axioms` uses. -/
instance : MonadEnv (StateT Environment IO) where
  getEnv := get
  modifyEnv f := modify f

unsafe def main (args : List String) : IO UInt32 := do
  let path := args.head!
  -- Optional `L:C` arguments: only tactics starting at these positions get their goals pretty-printed
  -- (printing every node's goals dominates the cost on Mathlib-sized contexts).
  let want : List (Nat × Nat) := args.tail.filterMap fun s =>
    match s.splitOn ":" with
    | [l, c] => some (l.toNat!, c.toNat!)
    | _ => none
  let input ← IO.FS.readFile path
  Lean.initSearchPath (← Lean.findSysroot)
  enableInitializersExecution
  let inputCtx := Parser.mkInputContext input path
  let (header, parserState, messages) ← Parser.parseHeader inputCtx
  let (env, messages) ← processHeader header {} messages inputCtx
  let cmdState := { Command.mkState env messages {} with infoState.enabled := true }
  let s ← IO.processCommands inputCtx parserState cmdState <&> Frontend.State.commandState
  let fm := inputCtx.fileMap
  for t in s.infoState.trees.toList do
    for (ctx, ti) in collect none t #[] do
      match ti.stx.getPos?, ti.stx.getTailPos? with
      | some p, some e =>
        let q := fm.toPosition p
        if !(want.isEmpty || want.contains (q.line, q.column)) then continue
        let before ← ppGoals ctx ti.mctxBefore ti.goalsBefore
        let after ← ppGoals ctx ti.mctxAfter ti.goalsAfter
        IO.println (Json.compress <| Json.mkObj [
          ("kind", "tactic"), ("start", posJson fm p), ("end", posJson fm e),
          ("stx", toString ti.stx.getKind),
          ("goalsBefore", toJson before), ("goalsAfter", toJson after)])
      | _, _ => pure ()
  -- Axioms of every theorem declared in this file, read from the environment (no name guessing).
  let env := s.env
  for (n, ci) in env.constants.map₂.toList do
    match ci with
    | .thmInfo _ =>
      if !n.isInternal then
        let (axs, _) ← (collectAxioms n : StateT Environment IO (Array Name)).run env
        IO.println (Json.compress <| Json.mkObj [
          ("kind", "axioms"), ("name", toString n), ("axioms", toJson (axs.toList.map toString))])
    | _ => pure ()
  for m in s.messages.toList do
    let sev := match m.severity with | .error => "error" | .warning => "warning" | .information => "info"
    IO.println (Json.compress <| Json.mkObj [
      ("kind", "message"), ("severity", sev),
      ("line", m.pos.line), ("col", m.pos.column), ("text", ← m.data.toString)])
  return 0
