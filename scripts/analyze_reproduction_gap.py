"""Separate demonstrated differences from unverified causes of paper gaps."""
from pathlib import Path
import json,csv
import numpy as np
from scipy.io import loadmat

root=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text(encoding='utf-8'))
p=read(root/'configs/paper_protocol.json'); target=p['targets_table2_homo']['Our dataset']
rows=[]
for i in range(1,21):
    old=read(root/'results'/f'paper_vlfeat_pair{i}_native/run.json')
    new=read(root/'results'/f'baseline_pair{i}_native/run.json')
    audit=next(x for x in read(root/'analysis/paper_vlfeat_metric_audit.json') if x['pair']==i)
    d={'pair':i,'vlfeat':old['metrics'],'matlab':new['metrics'],
       'initial_seam_pixels':audit['initial']['seam_pixels'],
       'final_seam_pixels':audit['corrected']['seam_pixels'],
       'initial_standard_rmse':audit['initial']['standard_patch_rmse'],
       'final_standard_rmse':audit['corrected']['standard_patch_rmse'],
       'warning':'Maximum number of trials reached' in (root/'results'/f'paper_vlfeat_pair{i}_native/console.log').read_text(encoding='utf-8'),
       'initial_frontend_ssim_delta':old['metrics']['initial'][2]-new['metrics']['initial'][2]}
    mat=root/'analysis/alignment_diagnosis'/f'pair{i}.mat'
    if mat.is_file():
        loaded=loadmat(mat,simplify_cells=True)
        diag=loaded['row']
        d['precision_diagnostic']={k:np.asarray(v).tolist() for k,v in diag.items()}
        d['original_coordinate_dtype']=str(loaded['x'].dtype)
    rows.append(d)
conventions={}
for stage,key,count in [('initial','initial','initial_seam_pixels'),('lpam','corrected_frames','final_seam_pixels')]:
    values=np.array([x['vlfeat'][key] for x in rows]); t=np.array(target[stage])
    mean=values.mean(axis=0); pooled=np.average(values,axis=0,weights=[x[count] for x in rows])
    conventions[stage]={'target':t.tolist(),'pair_mean':mean.tolist(),'pair_mean_gap':(mean-t).tolist(),
        'seam_pixel_weighted_mean':pooled.tolist(),'weighted_gap':(pooled-t).tolist()}
result={'scope':'20 visually identified Figure 4 pairs; no per-pair paper oracle is available',
        'conventions':conventions,'rows':rows,
        'precision_pairs_checked':sum('precision_diagnostic'in x for x in rows),
        'ransac_warning_pairs':[x['pair'] for x in rows if x['warning']],
        'frontend_sensitive_pairs_ranked':[x['pair'] for x in sorted(rows,key=lambda x:abs(x['initial_frontend_ssim_delta']),reverse=True)],
        'literal_assembly_metric_mean':np.mean([x['vlfeat']['literal_upstream'] for x in rows],axis=0).tolist()}
budget_path=root/'analysis/alignment_diagnosis/budget_diagnosis.json'
if budget_path.is_file():
    budget=read(budget_path)
    result['budget_diagnostic']={'changed_pairs':[r['pair'] for r in budget if r['H_delta']>1e-10],
        'initial_mean_metrics':np.mean([r['initial_metrics'] for r in budget],axis=0).tolist(),
        'note':'20000 trials; fixed seed and threshold. Diagnostic only; does not replace the reference.'}
(root/'analysis/reproduction_gap_diagnosis.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
with (root/'analysis/frontend_pair_comparison.csv').open('w',encoding='utf-8-sig',newline='')as f:
    w=csv.writer(f);w.writerow(['pair','initial_ssim_matlab','initial_ssim_vlfeat','delta','inliers_vlfeat','ransac_warning'])
    for x in rows:
        run=read(root/'results'/f"paper_vlfeat_pair{x['pair']}_native/run.json")
        w.writerow([x['pair'],x['matlab']['initial'][2],x['vlfeat']['initial'][2],x['initial_frontend_ssim_delta'],run['features']['inliers'],x['warning']])
lines=['# 精确复现差距诊断','',
       '本轮保留严格历史基线，额外做数值精度对照、聚合方式核查和图像/掩膜组合核查。不以论文均值为目标扫描种子、阈值或图像子集。','',
       '## 已验证的事实','',
       '- 原始代码文件哈希未改变；当前 MATLAB-SIFT 与历史 VLFeat 两条流水线分开保存。',
       '- 初始 SSIM 就存在 0.01808 的差距；LPAM 提升幅度相差约 0.00346，最终差距约 0.02154。此分解是数值分解，不是因果贡献率。',
       '- 从 VLFeat 改成 MATLAB SIFT 会改变结果，但恢复 VLFeat 后仍未匹配，所以特征模块变化不是充分解释。',
       f"- RANSAC 达到试验上限的历史版案例：{result['ransac_warning_pairs']}。这是需核查的配准风险，不能单凭警告断言配准错误。",'',
       '## 受控核查','',
       f"- 单应矩阵重复计算：已检查 {result['precision_pairs_checked']}/20；历史 H 重算误差全部为 0。匹配坐标实际为 float64，显式 double 是无操作核查，不能称为独立单/双精度敏感性实验。所有匹配坐标都保留，可用于重建配准。",
       '- MATLAB svd(A,0) 在 8×9 四点 DLT 问题上保留 9×9 的 V；零空间残差约 1.7e-15，未发现丢失零空间的问题。',
       '- 两种常见聚合（对图像对等权平均、按接缝像素数加权）均已计算；均不能同时匹配论文的四项指标，不能换一种平均后只报告接近的 SSIM。',
       '- 标准 RMSE 与官方 RGB L2 已分别计算。公式不同，但更换公式不能解释 SSIM 和 ZNCC 的差距，因此不是完整根因。',
       '- 按原版 main.m 用原图像加新掩膜，历史版 SSIM 为 0.66933；使用 Algorithm 1 返回的修正图像为 0.72046。前者也不能得到论文的 0.742。该集成差异不能单独解释论文均值。','',
       '## 尚未证实的原因','',
       '1. 作者使用的 MATLAB/RANSAC 版本、停止条件或原始配准缓存可能不同。需比较作者的 H 或初始掩膜，不能仅凭最终均值推断。',
       '2. 20 对图已按场景与 Figure 4 对应，但没有作者发布的输入校验和、预处理尺寸及左右顺序清单，无法证明字节与处理方向完全相同。',
       '3. 论文整套数据聚合脚本和精确运行入口未提供。现有评分函数来自作者发布后的补充，是否与出表环境完全一致仍需确认。','',
       '## 当前结论与下一步','',
       '当前不能认定为精确复现，也没有证据证明本地算法主体实现错误。最有区分力的下一步是取得任意一对的作者初始单应矩阵/对齐图像/初始接缝，以及该对四项分数；可立即区分输入、配准与评价三层差异。',
       '作者询问草稿见 AUTHOR_QUESTIONS.txt（未发送）。在没有参考中间结果前，不通过挑选数据或扫种子逼近均值。','']
if 'budget_diagnostic'in result:
    b=result['budget_diagnostic']
    lines += ['## RANSAC 预算受控实验','',
              '保持特征、随机种子和阈值，只把最大次数从 2000 提高到 20000。',
              f"发生配准变化的图像对：{b['changed_pairs']}。新的初始四项均值：{b['initial_mean_metrics']}。",
              '初始 SSIM 从 0.68792 降到 0.67407，离论文 0.706 更远。迭代预算确实会影响部分场景，但增加预算不能解释或消除当前差距，因此不采用该改动替换严格基线。',
              '大视差多平面场景中，更多几何内点不一定对应更好的拼接接缝。这里是解释候选，不是已经证实的逐对错误根因。','']
(root/'analysis/精确复现差距诊断.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'precision_pairs_checked':result['precision_pairs_checked'],'frontend_sensitive_pairs':result['frontend_sensitive_pairs_ranked'][:5]}))
