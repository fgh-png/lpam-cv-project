"""Build transparent paper-target gaps, exploratory ablations and case panels."""
from pathlib import Path
import csv
import hashlib
import json
import statistics
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'analysis'
OUT.mkdir(exist_ok=True)
protocol = json.loads((ROOT/'configs/paper_protocol.json').read_text(encoding='utf-8'))
target = protocol['targets_table2_homo']['Our dataset']
tol = np.asarray(protocol['printed_precision_tolerance'])

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def runs(prefix):
    return [read(p) for i in range(1,21)
            if (p:=ROOT/'results'/f'{prefix}_pair{i}_native'/'run.json').is_file()
            and read(p)['status']=='completed']

def compare(rows):
    result={'completed':len(rows), 'expected':20, 'metrics':{}}
    for stage, key in [('initial','initial'),('lpam','corrected_frames')]:
        if not rows: continue
        avg=np.mean([r['metrics'][key] for r in rows],axis=0)
        gap=avg-np.asarray(target[stage])
        result['metrics'][stage]={'mean':avg.tolist(),'target':target[stage],
            'signed_gap':gap.tolist(), 'within_printed_precision':(abs(gap)<=tol).tolist()}
    result['numeric_match']=len(rows)==20 and all(all(s['within_printed_precision']) for s in result['metrics'].values())
    result['claim']='Numeric match only; dataset identification, metric-definition caveat and protocol audit still apply.'
    return result

base=runs('baseline'); historical=runs('paper_vlfeat')
guards=[read(p) for i in range(1,21)
        if (p:=ROOT/'results/guard_study_v1'/f'pair{i}'/'run.json').is_file()]
summary={'paper_target':protocol['primary_local_target'], 'matlab_frontend':compare(base),
         'paper_vlfeat_frontend':compare(historical), 'guard_completed':len(guards),
         'study_scope':protocol['study_status'], 'ablations':{}}
for mode in ['audit','quality','boundary','combined']:
    if not guards: continue
    avg=np.mean([r[mode]['metrics'] for r in guards],axis=0)
    summary['ablations'][mode]={'mean_metrics':avg.tolist(),
        'fixed_initial_seam_ssim':statistics.mean(r[mode]['fixed_initial_seam_ssim'] for r in guards),
        'accepted':sum(r[mode]['accepted'] for r in guards),
        'proposed':sum(r[mode]['proposed'] for r in guards),
        'own_seam_ssim_regressions_vs_initial':[r['pair'] for r in guards
            if r[mode]['metrics'][2]<r['initial_fixed_ssim']-1e-10],
        'fixed_initial_seam_ssim_regressions_vs_initial':[r['pair'] for r in guards
            if r[mode]['fixed_initial_seam_ssim']<r['initial_fixed_ssim']-1e-10],
        'audit_clone_max_error':max(r['audit_max_image_error'] for r in guards),
        'audit_clone_mask_errors':sum(r['audit_mask_errors'] for r in guards),
        'mean_seconds_including_diagnostics':statistics.mean(r[mode]['seconds_including_gate_diagnostics'] for r in guards)}
(OUT/'protocol_results.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
with (OUT/'per_pair_metrics.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.writer(f); writer.writerow(['frontend','pair','stage',*protocol['code_metric_names']])
    for name,rows in [('matlab',base),('vlfeat_paper',historical)]:
        for r in rows:
            for stage in ['initial','literal_upstream','corrected_frames']:
                writer.writerow([name,r['pair_id'],stage,*r['metrics'][stage]])

lines=['# LPAM：评价协议、失败分析与改进实验','',
       '## 当前结论','',
       '论文已下载并检查第 4–7 页。第一阶段目标是 **Table 2 / Homo / Our dataset / 20 对图**。',
       '仓库 20 对场景按顺序与 Figure 4 对应（人工视觉核对；作者未提供数据校验清单）。',
       'Table 1 和 Table 3 用 REW，不能用当前 Homo 数值直接声称复现。完整论文还包含 Parallax 35 对、SEAGULL 24 对以及其他配准/接缝算法。','',
       '## 论文评价协议','',
       '- 检测窗口 21×21，SIFT flow 的 sigmoid β=8；最终评价窗口固定 21×21。',
       '- 按各方法自身接缝上的像素逐点取邻域，计算四项局部一致性指标，再沿接缝平均（式 6–9）；不是与真值全景图比较。',
       '- 本项目对图像对等权取算术平均。论文未附整套数据的聚合脚本，这一约定仍需作者确认。',
       '- 严格保留官方评分器：边缘裁剪、重叠区外置零、RGB 分通道 SSIM、样本标准差 ZNCC、Inf→100、NaN→0。',
       '- 官方第一项是平均 RGB L2，和标准 RMSE 不同。两种定义单独存档，禁止为了凑表改公式。',
       '- 原版 main.m 最后拼接使用了未局部修正的图像；同时保存字面结果和 Algorithm 1 对应的修正图像结果。此处属于集成修正。',
       '- Table 4 单列 seam-cutting 与 LPAM 耗时，排除初始配准。本实验消融时间含额外诊断，不能拿去直接对照 Table 4。','',
       '## 与论文数值逐项比较','',
       '| 版本 / 阶段 | 平均 RGB L2 ↓（论文称 RMSE） | PSNR ↑ | SSIM ↑ | ZNCC 距离 ↓ |',
       '|---|---:|---:|---:|---:|']
for stage in ['initial','lpam']:
    lines.append('| 论文 Homo / '+stage+' | '+' | '.join(f'{v:.5f}' for v in target[stage])+' |')
for label,key in [('当前 MATLAB SIFT','matlab_frontend'),('恢复 VLFeat','paper_vlfeat_frontend')]:
    item=summary[key]
    for stage,s in item['metrics'].items():
        lines.append(f"| {label} ({item['completed']}/20) / {stage} | "+' | '.join(f'{v:.5f}' for v in s['mean'])+' |')
for label,key in [('当前 MATLAB SIFT','matlab_frontend'),('恢复 VLFeat','paper_vlfeat_frontend')]:
    lines += ['',f"**{label}：全部 8 个值在论文印刷精度内匹配 = {summary[key]['numeric_match']}。**",'']
lines += ['数值差值、逐项精度检查在 `protocol_results.json`；逐对原始结果在 `per_pair_metrics.csv`。',
          '恢复版依据作者提交记录：2025-12-05 将 VLFeat 换成 MATLAB SIFT。原版采用 VLFeat 0.9.21，PeakThresh=0、EdgeThresh=500、vl_ubcmatch 默认匹配；新版还新增去重。此变化会传递到 H、初始接缝和 LPAM 区域。', '',
          '## 失败案例：观察与假设分开','',
          '| 图像对 | 可见现象 / 测量 | 可能原因与限度 |',
          '|---|---|---|',
          '| 1：校园、行人 | 人物重复仍可见；自身接缝 SSIM 0.7176→0.6616，但原接缝固定位置 SSIM 反而略升 | 移动物体或多深度对应不一致可能参与；只优化局部图像一致性无法保证物体完整。需结合输入检查，不能仅凭分数归因。 |',
          '| 10：房屋、自行车 | 自行车重复仍可见，SSIM 0.5717→0.5485 | 墙面/前景深度差、遮挡及细结构匹配是候选原因；局部光流不能保证消除重复物体。 |',
          '| 11：货架、人物 | SSIM 0.7614→0.7589，小幅下降，重复纹理区域难核对 | 纹理重复、遮挡、插值或接缝移位都可能影响；目前不是已证实的单一根因。 |',
          '| 18：建筑窗框 | 作为改善对照，SSIM 0.8362→0.8865 | 用于同时展示有效场景，避免只挑失败或成功样例。 |','',
          '论文 Figure 6 自身也展示失败：小修正区域内存在明显结构错位时，sigmoid 过渡仍可能不平滑。Table 3 甚至显示去掉 sigmoid 会提高局部分数，却可能增加区域外伪影。', '',
          '## 改进 v1：质量与边界联合接受/回退','',
          '保持官方区域提取、SIFT flow、局部 graph cut 不变；每个候选修正单独决定是否提交图像与掩膜。',
          '1. 质量条件：在原始接缝的相同采样点、相同重叠掩膜上检查局部 1−SSIM，不得增大。',
          '2. 边界条件：拼接图跨修正框边缘的平均 RGB 跳变不得超过原来的 1.05 倍再加 0.0001。阈值在批量实验前固定，未扫描调参。',
          '3. 四组消融：audit（无门控）、仅质量、仅边界、联合。audit 必须逐像素/逐掩膜等于官方输出，防止因改写主流程造成不公平比较。',
          '4. 该门控直接优化一致性代理指标，边界跳变又受真实纹理影响；拒绝修正可能同时丢掉有效改善。需要报告回退比例和失败数，不能只展示均分。',
          '这不是新的通用算法结论。20 对初始结果在设计前已看过，全部属于探索数据；不得称为未见测试集。下一阶段应冻结方案后在独立数据验证。', '',
          f'### 当前消融结果（{len(guards)}/20）','',
          '| 方法 | 自身接缝 SSIM | 固定原接缝 SSIM | 接受 / 候选区域 | 自身接缝 SSIM 退化图像对 |',
          '|---|---:|---:|---:|---|']
for mode,s in summary['ablations'].items():
    lines.append(f"| {mode} | {s['mean_metrics'][2]:.5f} | {s['fixed_initial_seam_ssim']:.5f} | {s['accepted']}/{s['proposed']} | {s['own_seam_ssim_regressions_vs_initial']} |")
if len(guards)==20:
    lines += ['', '**首轮结论：v1 未实现整体指标提升。** 仅质量条件对固定原接缝 SSIM 有微小改善，但自身接缝 SSIM、RGB L2 与 PSNR 略差；边界/联合门控消除了这批数据中相对初始接缝的 SSIM 退化，却使平均 SSIM 从 0.73643 降到 0.72644。联合模式只接受 23/54 个区域，与仅边界模式相同，说明本批次质量条件没有提供额外筛选作用。',
              '这组消融使用 MATLAB-SIFT 对齐缓存，不是 VLFeat 基线的改进结果。它证明了实现一致性与回退机制，也说明该门控过于保守，不能宣称改进成功。', '',
              '### 后续候选方案（设计完成，尚未实测）', '',
              '**保留 21×21 检测与评价窗口，扩大局部配准的上下文，并约束写回边界。** 对误差连通区域的修正框额外取上下文，使用上下文估计 SIFT flow；仅在修正支持区写回，通过到支持区边缘的距离平滑衰减位移。这样针对的是配准上下文不足和矩形区域拼接跳变，区别于原论文已经做过的检测窗口尺寸消融。',
              '建议分开验证：原版、仅增加配准上下文、仅边缘衰减、两者联合；最终质量评价始终固定 21×21。记录新增匹配区域、耗时、边界不连续、物体重复与直线形变。参数应在开发数据确定后冻结，再用独立数据验证。其创新性和有效性尚需实验支持。']
lines += ['', 'audit 复核最大图像误差和掩膜错误数在 JSON 中。原版局部 graph cut 可能扩展图像支持区边缘的掩膜覆盖，本实验记录 added/lost coverage，没有静默改变原版。','',
          '## 复现实验入口','',
          '```matlab',"addpath('LPAM_Project/matlab');",'run_paper_frontend_batch(); % 需先解压 VLFeat 到 third_party',
          'run_guard_study(); % 新运行目录；已有完成结果不覆盖',"audit_metric_protocol('baseline');",'```','',
          '```powershell','D:/Python313/python.exe LPAM_Project/scripts/report_protocol_study.py','```','',
          '## 尚未完成与验收条件','',
          '- 历史特征流程与现有流程的论文指标差距逐项检查；全部 8 项匹配后仍保留评分定义差异说明。',
          '- 精确匹配仍有差距时，核对 MATLAB 版本、VLFeat 二进制、RANSAC、作者配准缓存与数据聚合方式；不要扫描随机种子凑结果。',
          '- Parallax 35 对、SEAGULL 24 对的精确清单以及 REW 配准实验尚未完成；不能声称完整复现全部表格。',
          '- 改进只有在独立数据、固定参数、视觉与量化证据一致后才能写成有效结论。','',
          '## 来源','',
          '[ICCV 正式论文](https://openaccess.thecvf.com/content/ICCV2025/papers/Liao_Leveraging_Local_Patch_Alignment_to_Seam-cutting_for_Large_Parallax_Image_ICCV_2025_paper.pdf)',
          '[官方代码](https://github.com/tlliao/LPAM_seam-cutting)',
          '[SIFT 更换提交](https://github.com/tlliao/LPAM_seam-cutting/commit/babe3eece45f30025d80cecfc34a8230e9a7d464)',
          '[VLFeat 官方下载](https://www.vlfeat.org/download.html)','']
(OUT/'AUTHOR_QUESTIONS.txt').write_text(
    'Draft only - not sent.\n\n'
    'Subject: Reproducing Table 2 (Homo, your 20-pair dataset) of LPAM\n\n'
    'Dear Prof. Liao,\n\n'
    'We are reproducing LPAM for a computer vision course. We used the 20 bundled pairs, '
    'native resolution, MATLAB R2024b, the supplied Windows MEX binaries, seed 0 and the '
    'published defaults. We also restored VLFeat 0.9.21 with PeakThresh=0, EdgeThresh=500 '
    'and default vl_ubcmatch from commit 9b4a4c7, since the SIFT frontend changed after publication.\n\n'
    'We evaluate seamBlending on the corrected image outputs returned by seamImproving '
    '(Algorithm 1). The literal main.m composite uses the pre-correction image variables; '
    'we retained that output separately.\n\n'
    'Order: first score / PSNR / SSIM / ZNCC distance. Pair-level arithmetic means:\n'
    + '\n'.join(f"{stage}: ours={s['mean']}; paper={s['target']}" for stage,s in summary['paper_vlfeat_frontend']['metrics'].items())
    + '\n\nCould you clarify the following?\n'
    '1. Are Imgs/1_l through 20_r exactly the Table 2 Our dataset inputs, with the same left/right order and resolution?\n'
    '2. Which MATLAB version and initial homography estimator/settings produced the Table 2 Homo row? Could the aligned images, homographies or initial seam masks be shared?\n'
    '3. Does the table use the exact uploaded seamBlending scorer? Its first score is mean RGB Euclidean distance, rather than conventional RMSE.\n'
    '4. Is aggregation an unweighted average over pairs, or pooled seam pixels? Is the overlap mask recomputed after warping?\n'
    '5. Could you share the exact 35 Parallax and 24 SEAGULL pair manifest and the REW evaluation entry point?\n\n'
    'We preserve all results and do not tune seeds or thresholds to force agreement. Thank you for your help.\n', encoding='utf-8')
(OUT/'研究进展与评价协议.md').write_text('\n'.join(lines),encoding='utf-8')

# Scientific contact sheet for inspection; source composites are untouched.
font_path='C:/Windows/Fonts/arial.ttf'
font=ImageFont.truetype(font_path,20)
sheet=Image.new('RGB',(1440,4*340),(245,247,250)); draw=ImageDraw.Draw(sheet)
for row,pair in enumerate([1,10,11,18]):
    candidates=[('Initial',ROOT/'results'/f'baseline_pair{pair}_native'/'initial_seam.png'),
                ('LPAM reference',ROOT/'results'/f'baseline_pair{pair}_native'/'lpam_corrected_frames.png'),
                ('Combined gate',ROOT/'results/guard_study_v1'/f'pair{pair}'/'combined.png')]
    for col,(title,path) in enumerate(candidates):
        x,y=col*480,row*340
        draw.text((x+12,y+8),f'Pair {pair} | {title}',fill=(19,37,61),font=font)
        if path.is_file():
            im=ImageOps.contain(Image.open(path).convert('RGB'),(466,295))
            sheet.paste(im,(x+7+(466-im.width)//2,y+38+(295-im.height)//2))
sheet.save(OUT/'failure_comparison.png')
print(json.dumps({'historical_complete':len(historical),'guard_complete':len(guards),
    'matlab_numeric_match':summary['matlab_frontend']['numeric_match'],
    'vlfeat_numeric_match':summary['paper_vlfeat_frontend']['numeric_match']}))
