"""Adapter giving units_lex the (units, qwords, mismatch(E, U, Q)) interface used by a18/eval_units.py."""
import units_lex as UL
units = UL.units
def qwords(q): return (UL.qwords(q), UL.qnouns(q))
def mismatch(E, U, QN): return UL.mismatch(E, U, QN[0], QN[1])
