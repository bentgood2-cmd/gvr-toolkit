import json,sys
for f in sys.argv[1:]:
    try: R=json.load(open(f'results/r2_{f}.json'))
    except FileNotFoundError: print(f,'missing'); continue
    p=lambda k: f"{R[k]['pct']} ({R[k]['k']}/{R[k]['n']})" if k in R else '-'
    print(f'\n{f}: acc',p('model_accuracy'),'| ext',R['extraction'],'| round1:',R.get('round1_extractor'),'| untrained',R['untrained_model'])
    print(' fit real',p('fit_real_codes'),'shuf',p('fit_shuffled_codes'),'untr',p('fit_untrained_codes'),'| LANG',p('language_predicts_model'),'| wrong:',p('predicts_model_when_model_wrong'),p('language_correct_when_model_wrong'))
    if 'write' in R:
        print(' prims',list(R['primitives']),R['bits'],'closure',R['closure'],'branch',p('branching'),R['branching_mean_passes'])
        for n,w in R['write'].items(): print('  len',n,*(f"{k} {w[k]['pct']} [{w[k]['lo']},{w[k]['hi']}]" for k in ('compiled','latent_cpu','text_chain')),'passes',w['compiled_passes'],w['text_chain_passes'])
