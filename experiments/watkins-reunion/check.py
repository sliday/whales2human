"""Report reproducibility, separating exact discrete results from rounded numeric comparisons."""
from pathlib import Path
import json,sys,math
def reduce(primary,energy,control=None,stress=None,omissions=None):
    s={'four_receiver_lengths':list(primary['demultiplexed_sample_counts'].values()),
       'fit_clock':primary['combined_clock_offset_rate'],
       'central_scores':{k:v['central_NCC'] for k,v in primary['pdf_chart_to_excerpt'].items()},
       'max_receiver_fit_NCC':max(v['train_NCC'] for v in primary['pdf_chart_to_excerpt'].values()),
       'changed_middle_boxes_no_influence':[v['hidden_boxes_zero_influence']for v in primary['pdf_chart_to_excerpt'].values()],
       'pre_change_order_all_four_leave_one_outs_per_setting':[],
       'per_setting_disparity_ms':[],'independent_energy_ms':[],
       'toy_range_counterexample_ms':primary['toy_geometry']['max_receiver_lag_disparity_ms']}
    for z in primary['no_overlap_comparison']:
        f=z['source_fingerprint_disparity_ms'];seq=[f[str(i)] for i in range(2,19,2)]
        s['per_setting_disparity_ms'].append([q[0] if q else None for q in seq])
        s['pre_change_order_all_four_leave_one_outs_per_setting'].append(
            all(seq[n][3][i]>seq[n+1][3][i] for n in range(3)for i in range(4)))
    for z in energy:s['independent_energy_ms'].append([z['even_max_ms'][str(i)]for i in range(2,19,2)])
    if 'long_same_encounter_control' in primary:s['long_hidden_center']=primary['long_same_encounter_control']
    if control:s['random_controls']=control
    if stress:s['clock_uncertainty']=stress
    if omissions:
        s['pulse_omission_test']=[{'first_three_two_out_ms':[z['2'][str(i)]['interval_ms']for i in [2,4,6]],
          'fourth_two_out_unfiltered_ms':z['2']['8']['interval_ms'],'worst_single_fourth_ms':z['2']['8']['greatest_single_bar_ms'],
          'worst_fourth_reciprocity_ms':z['2']['8']['witness_max_reciprocity_ms'],
          'quality_1ms_fourth':z['post_hoc_quality_ms']['1']['8']['interval_ms'],
          'quality_point3ms_fourth_unscorable':z['post_hoc_quality_ms']['0.3']['8'] is None}for z in omissions]
    return s

def compare(a,b,p=''):
    if isinstance(a,dict):
        assert isinstance(b,dict),p
        allowed_missing={'long_hidden_center','random_controls','clock_uncertainty','pulse_omission_test'} if not p else set()
        assert set(a).issubset(b) and (set(b)-set(a)).issubset(allowed_missing),(p,set(a)^set(b))
        for k in a: compare(a[k],b[k],p+'/'+k)
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),p
        for i,(x,y) in enumerate(zip(a,b)):compare(x,y,p+'/'+str(i))
    elif type(a) is float:
        assert math.isfinite(a) and abs(a-b)<=1e-4,(p,a,b)
    else:assert a==b,(p,a,b)
if __name__=="__main__":
    q=list(map(Path,sys.argv[1:]));v=[json.loads(x.read_text()) for x in q]
    assert 2<=len(v)<=5,"pass primary.json energy.json optionally clock-controls.json sensitivity.json omissions.json"
    out=reduce(*v);exp=json.loads((Path(__file__).parent/'expected.json').read_text())
    compare(out,exp)
    assert all(x==2342014 for x in out['four_receiver_lengths']) and len(out['four_receiver_lengths'])==4
    assert len(out['independent_energy_ms'])==4 and len(out['per_setting_disparity_ms'])==3
    if len(v)>=3: assert 'long_hidden_center' in out and 'random_controls' in out
    if len(v)>=4: assert 'clock_uncertainty' in out
    assert all(out['pre_change_order_all_four_leave_one_outs_per_setting'])
    for scores in out['per_setting_disparity_ms']+out['independent_energy_ms']:
        assert scores[0]>scores[1]>scores[2]>scores[3]>max(scores[6:]) and scores[4:6]==[None,None]
    print('PASS: same date, 4 channels, 19 printed series; 7/9 exclusive comparisons scorable; 2 matched-count comparisons not scorable because of overlaps in their bracketing series.')
    print('PASS: pre-change order in all primary and independent settings; leave any one hydrophone out; no body distance or meaning inferred.')
    if len(v)>=3: print('PASS: long source, no scrambled schedule equal to the real temporal pattern in this replay.')
    if len(v)>=4: print('PASS: deliberate clock perturbation can break the result; scored and unscorable clocks recorded separately.')

    if len(v)==5:
        assert len(out['pulse_omission_test'])==3
        for a in out['pulse_omission_test']:
            b=a['first_three_two_out_ms']
            assert b[0][0]>b[1][1] and b[1][0]>b[2][1]
            assert a['quality_1ms_fourth'][1]<2 and a['quality_point3ms_fourth_unscorable']
        assert out['pulse_omission_test'][0]['worst_single_fourth_ms']>30
        print('PASS: first three pre-change comparisons survive two common-pulse omissions; fourth can fail or become unscorable.')
