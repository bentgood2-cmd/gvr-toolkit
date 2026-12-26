"""Make a tiny random gpt-oss model with a real tokenizer: no knowledge, but every tensor and code path is real."""
import sys, numpy as np, gguf
src, dst = sys.argv[1:3]
r = gguf.GGUFReader(src); f = r.fields
get = lambda k: f[k].contents()
toks = get('tokenizer.ggml.tokens'); V, D, L, H, K, EX, FF = len(toks), 64, 6, 4, 2, 4, 32
w = gguf.GGUFWriter(dst, 'gpt-oss'); rng = np.random.default_rng(7)
w.add_context_length(4096); w.add_embedding_length(D); w.add_block_count(L); w.add_head_count(H); w.add_head_count_kv(K)
w.add_key_length(16); w.add_value_length(16); w.add_feed_forward_length(FF); w.add_expert_feed_forward_length(FF)
w.add_expert_count(EX); w.add_expert_used_count(2); w.add_layer_norm_rms_eps(1e-5); w.add_rope_freq_base(10000.0); w.add_sliding_window(8)
w.add_tokenizer_model('gpt2'); w.add_tokenizer_pre(get('tokenizer.ggml.pre')); w.add_token_list(toks)
w.add_token_types(get('tokenizer.ggml.token_type')); w.add_token_merges(get('tokenizer.ggml.merges')); w.add_eos_token_id(int(get('tokenizer.ggml.eos_token_id')))
t = lambda n, *s, k=.1, d=np.float32: w.add_tensor(n, (rng.standard_normal(s) * k).astype(d))
emb = (rng.standard_normal((V, D))).astype(np.float32); w.add_tensor('token_embd.weight', emb)
w.add_tensor('output_norm.weight', (1 + .3 * rng.standard_normal(D)).astype(np.float32)); t('output.weight', V, D, k=.9, d=np.float16)
for i in range(L):
    b = f'blk.{i}.'
    for n in ('attn_norm', 'post_attention_norm'): w.add_tensor(b + n + '.weight', np.ones(D, np.float32))
    t(b + 'attn_q.weight', 64, D); t(b + 'attn_k.weight', 32, D); t(b + 'attn_v.weight', 32, D); t(b + 'attn_output.weight', D, 64)
    t(b + 'attn_q.bias', 64); t(b + 'attn_k.bias', 32); t(b + 'attn_v.bias', 32); t(b + 'attn_output.bias', D); t(b + 'attn_sinks.weight', H)
    t(b + 'ffn_gate_inp.weight', EX, D); t(b + 'ffn_gate_inp.bias', EX)
    for n, s in (('gate', (EX, FF, D)), ('up', (EX, FF, D)), ('down', (EX, D, FF))): t(b + f'ffn_{n}_exps.weight', *s, k=.3); t(b + f'ffn_{n}_exps.bias', EX, s[1])
w.write_header_to_file(); w.write_kv_data_to_file(); w.write_tensors_to_file(); w.close()
