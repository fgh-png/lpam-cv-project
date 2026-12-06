function [warp1,warp2,info]=register_texture_vlfeat(img1,img2,parameters)
% Restore the official pre-Dec-2025 SIFT frontend without editing upstream.
% Historical source: 9b4a4c7243e016308bf5d01f912511070031a12b/siftMatch.m
% Removal diff: babe3eece45f30025d80cecfc34a8230e9a7d464
% Preserve floating [0,1] grayscale scale, peak=0, edge=500, ubcmatch default,
% and absence of the later duplicate-removal step.
[kp1,ds1]=vl_sift(single(rgb2gray(img1)),'PeakThresh',0,'edgethresh',500);
[kp2,ds2]=vl_sift(single(rgb2gray(img2)),'PeakThresh',0,'edgethresh',500);
matches=vl_ubcmatch(ds1,ds2);
pts1=kp1(1:2,matches(1,:)); pts2=kp2(1:2,matches(2,:));
[m1,m2]=homoRANSAC(pts1,pts2,parameters);
H=calcHomo(m1,m2);
[warp1,warp2]=homographyAlign(img1,img2,H);
info=struct('vlfeat_version',vl_version,'peakthresh',0,'edgethresh',500, ...
    'keypoints',[size(kp1,2),size(kp2,2)],'matches',size(matches,2), ...
    'inliers',size(m1,2),'H',H,'historical_commit', ...
    '9b4a4c7243e016308bf5d01f912511070031a12b');
end
