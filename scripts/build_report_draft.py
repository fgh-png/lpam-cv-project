"""Generate an English IEEE-template draft from measured results, never invented data."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];out=root/'report';out.mkdir(exist_ok=True)
dev=json.loads((root/'analysis/adaptive_support_summary.json').read_text(encoding='utf-8'))
testpath=root/'analysis/adaptive_support_independent_summary.json'
test=json.loads(testpath.read_text(encoding='utf-8'))if testpath.is_file()else None
def table(data,caption,label):
    if not data:return 'Independent evaluation has not yet completed. No results are inferred.\n'
    rows=[]
    for name in ['original','fixed','adaptive','adaptive_no_geometry']:
        s=data['groups'][name];vals=s['mean_metrics'];n=name.replace('_',r'\_')
        rows.append(n+' & '+' & '.join(f'{v:.4f}'for v in vals)+r' \\')
    return '\n'.join([r'\begin{table}[t]\centering\footnotesize',r'\caption{'+caption+f" ({data['completed']}/{data['expected']} pairs completed)."+'}',r'\label{'+label+'}',r'\begin{tabular}{lrrrr}\toprule',r'Method & RGB L2 & PSNR & SSIM & ZNCC \\\midrule',*rows,r'\bottomrule\end{tabular}\end{table}'])
head=r'''\documentclass[lettersize,journal]{IEEEtran}
\usepackage{amsmath,amsfonts,graphicx,booktabs,url,cite}
\usepackage[T1]{fontenc}
\usepackage{hyperref}
\hypersetup{hidelinks}
\begin{document}
\title{Reproducing LPAM and Evaluating Risk-Driven Adaptive Correction Support}
\author{Project team: names, student IDs and contributions pending confirmation}
\markboth{Computer Vision Final Project -- Working Draft, Not for Submission}{LPAM Reproduction}
\maketitle
\begin{abstract}
We reproduce the classical Local Patch Alignment Module (LPAM) for large-parallax image stitching and investigate adaptive correction support. The work preserves SIFT Flow and graph-cut seam estimation rather than substituting a learned model. We restore a historical VLFeat frontend, audit the released evaluation formulas, and compare original LPAM, fixed expansion, risk-adaptive expansion and an acceptance ablation using identical cached alignments. We additionally prepare a small independently sourced image set with parameters frozen before observing its outputs. Experimental tables below contain only completed runs. The current work does not establish exact agreement with published LPAM table values or a general performance advantage. This draft requires final member information and remaining validation before submission.\\
Project repository: \url{https://github.com/fgh-png/lpam-cv-project}.
\end{abstract}
\begin{IEEEkeywords}image stitching, parallax, local alignment, seam cutting, reproducibility\end{IEEEkeywords}
\section{Introduction}
Large parallax can prevent a global projective alignment from simultaneously registering foreground and background. Seam cutting then has to navigate residual inconsistencies. LPAM~\cite{lpam} compensates locally around problematic seam regions, using SIFT Flow followed by a constrained local cut. Its limitation discussion identifies small correction patches as a possible source of insufficient smoothing space and proposes adaptive enlargement as future work. Thus enlargement alone is not a new observation of this project. Our hypothesis concerns an explicit decision policy: when to enlarge, which finite support to choose, and when to retain the original correction.

Our contributions are a traceable reproduction audit, a full-panorama prototype of risk-driven support selection, and controlled experiments documenting both benefits and regressions. No claim of literature-wide novelty is made for smoothstep tapering or Jacobian checks individually. The module must be assessed against fixed enlargement to distinguish adaptation from simply adding context.
\section{Related Work}
\subsection{Seam-based local refinement}
LPAM~\cite{lpam} detects low-quality seam neighborhoods, groups them into variable-sized rectangles, realigns the patches and recomputes the seam. The original implementation already varies correction-box size through connected components and the paper already studies detection-window sizes. Our final metric window stays fixed at $21\times21$. The original detector and a larger write-back support must not be conflated.
\subsection{Dense correspondence and parallax}
SIFT Flow~\cite{siftflow} provides the dense descriptor correspondence used by the released implementation. We retain its model and constants. Parallax-tolerant stitching~\cite{parallax} supplies an additional public input source. The additional data are used as a small frozen-configuration validation set, not a claim of reproducing the full paper benchmark.
\section{Technical Solution}
\subsection{Reference pipeline and audit}
Native-resolution inputs are converted to floating RGB. The historical frontend uses VLFeat 0.9.21, peak threshold zero, edge threshold 500 and default descriptor matching. Normalized-coordinate RANSAC uses four-point samples, distance threshold 0.01, 2000 trials and seed zero. The installed MATLAB implementation defaults to 99 percent confidence. Global warping and the initial graph cut are held fixed across proposed variants by loading the same saved intermediates.

The released demo combines old aligned images with new masks despite returning locally corrected images. We save both assemblies; the corrected-frame assembly follows Algorithm 1 of LPAM. This integration correction is not a proposed scientific contribution. Source hashes remain unchanged.
\subsection{Risk-driven support expansion}
For an original defect rectangle $B$, estimate the original correction displacement $u$. Define its sampling-map Jacobian $J=I+\nabla u$, a fold proxy $F_B=\mathrm{mean}[\det J\leq0]$, and $G_B$ as the 95th percentile of $\|\nabla u\|_F$. Expansion is triggered when $G_B>0.5$ or $F_B>0.01$. These are development choices, not guaranteed universal thresholds.

Candidate supports expand the four sides by 8, 16 and 32 pixels, clipped to the canvas. Candidates not wholly within the original valid overlap are skipped. This conservative restriction protects support validity but limits coverage near overlap boundaries. SIFT Flow is estimated on each candidate support, which is also its write-back region. The original directional sigmoid with $\beta=8$ is retained. At source-A-owned outer perimeter pixels, distance-based smoothstep weighting enforces zero displacement:
\begin{equation}
q=\min(1,d/b),\qquad g(q)=3q^2-2q^3,
\end{equation}
where $d$ is the distance to that owned perimeter and $b$ follows the documented band-width rule. The local cut preserves current valid perimeter labels. Zero boundary displacement does not guarantee freedom from interior folding.

Choose the smallest valid candidate whose fixed-core SSIM is no worse than the original local correction within $10^{-4}$, whose fixed-core fold fraction does not increase, and whose transition-ring gradient percentile does not exceed $G_B$. Core measurement uses the same original seam samples and overlap mask for all candidate scales, with windows clipped to the same original box. This avoids dilution by newly added background, but it is different from the final panorama's own-seam measurement. If no candidate qualifies, retain the original correction.

Expanded supports are processed sequentially and may overlap. Expanded cuts use current boundary masks; the original fallback retains upstream mask semantics. Support-overlap counts and decisions are logged. The disabled-extension branch must reproduce the original panorama and masks to $10^{-10}$.
\section{Experiments}
\subsection{Data and implementation}
The 20 bundled scenes visually correspond to LPAM Figure 4. All have been inspected and are development/reproduction data. An author-provided exact input manifest remains unavailable. MATLAB R2024b Update 10 with Image Processing and Computer Vision Toolboxes 24.2 and supplied Windows MEX binaries is used. The binaries execute successfully but have not been rebuilt locally. No network training, learned checkpoint or GPU is required.

The independent input plan fixes public-source order before observing new-method outputs. SHA-256 and perceptual-hash checks are supplemented by input-only scene review. Two scenes already inspected in paper illustrations are excluded before algorithm evaluation. The resulting five source IDs are 001,005,009,011,013. This is a small validation sample, not exhaustive generalization evidence. Freeze records and input hashes are supplied with the project.
\subsection{Metrics and controls}
We retain the released scorer's four consistency metrics around each output seam. Its first quantity is mean RGB Euclidean distance, although the paper labels it RMSE; conventional RMSE is stored separately. PSNR and RGB-channel SSIM compare local source patches, not a ground-truth panorama. ZNCC uses sample standard deviation and the released special-value handling. Independent reconstructions of all four formulas agree with the 40 historical before/after stage scores within $8\times10^{-15}$; this verifies local formula implementation, not the authors' original table environment.

We also report SSIM on the fixed original seam, coverage changes, region acceptance and local deformation diagnostics. Fixed expansion uses 16 pixels with the same candidate warping and taper. The adaptive acceptance ablation removes geometric acceptance checks but retains the risk trigger. Therefore it does not remove every geometric operation. All completed examples, including regressions, are counted.
\subsection{Published-table discrepancy}
For the authors' dataset under Homo alignment, published initial/final SSIM is 0.706/0.742. Restored VLFeat runs give 0.68792/0.72046. Initial H matrices reproduce exactly on all 20 pairs. Raising RANSAC trials to 20000 changes eight cases and reduces initial SSIM to 0.67407. Both pair-mean and seam-weighted aggregation fail to match all published values. The remaining discrepancy requires reference per-pair alignments, seam masks and scores; it is not eliminated by these audits.
\subsection{Full-panorama comparison}
'''
tail=r'''
\subsection{Failure analysis and scope}
An earlier acceptance-gate experiment on the MATLAB-SIFT frontend reduced some regressions but did not improve overall mean quality. Regional pilots suggested that context enlargement can help, while forcing all edges to identity can suppress useful alignment. Those pilots do not establish full-panorama improvements and are not merged into the VLFeat comparison as if they shared a baseline.

Adaptive support acceptance and final seam quality are distinct: a candidate can improve consistency on the original core while the recomputed seam moves to a less favorable region. Fold and gradient diagnostics also do not establish semantic correctness: repeated people or bicycles can persist. Overlapping sequential supports mean local Jacobian summaries are not the Jacobian of the full composed panorama.

Logged wrapper times include selection diagnostics; the original instrumented branch performs additional measurements too. A clean serial timing comparison with uninstrumented upstream code remains required before efficiency claims. Performance statements must be read with the completion counts in the tables.
\section{Discussion}
The support policy encodes a useful testable hypothesis but is not guaranteed to outperform fixed enlargement. Conservative overlap validity and geometric conditions may reject effective candidates, whereas fixed-core SSIM can fail to predict the quality of a moved seam. The latter is a mechanism-level limitation, not a reason to select test examples post hoc. Future revisions should separate development changes from an independent evaluation set. If independent results motivate changes, that set must be reclassified as development data.

Exact baseline reproduction remains separate from extension evaluation. Our paired local experiments can be inspected with a fixed executable reference, but they cannot be presented as reproducing every paper table. The other paper datasets, REW tables, MEX rebuild, full global deformation analysis and final clean-checkout validation are not silently treated as complete.
\section{Conclusion}
We establish a traceable LPAM implementation and develop risk-driven adaptive correction support without replacing the dense matching model. The experiments are designed to test the adaptation mechanism against fixed support enlargement and record regressions. Current evidence must be interpreted using the actual completed results and remaining checks. A universal improvement, exact paper-table match and submission-ready project are not claimed in this working draft.
\section{Description of Member Contributions}
Pending confirmation of all team members' names, student IDs and actual responsibilities. No contribution or identity is invented. This section and the final Chinese PDF filename must be completed before submission.
\begin{thebibliography}{3}
\bibitem{lpam} T. Liao, C. Zhao, L. Li, and H. Cao, ``Leveraging local patch alignment to seam-cutting for large parallax image stitching,'' in \emph{Proc. ICCV}, 2025, pp. 27262--27271.
\bibitem{siftflow} C. Liu, J. Yuen, and A. Torralba, ``SIFT flow: Dense correspondence across scenes and its applications,'' \emph{IEEE TPAMI}, vol. 33, no. 5, pp. 978--994, 2011.
\bibitem{parallax} F. Zhang and F. Liu, ``Parallax-tolerant image stitching,'' in \emph{Proc. CVPR}, 2014, pp. 3262--3269.
\end{thebibliography}
\end{document}
'''
text=head+table(dev,'Full-panorama development means','tab:dev')+'\n'+table(test,'Frozen independent validation means','tab:test')+tail
(out/'report_draft.tex').write_text(text,encoding='utf-8')
print('Draft source generated; member details and remaining validation are explicitly pending.')
