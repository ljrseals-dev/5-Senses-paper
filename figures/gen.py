pre=r'''\documentclass[tikz,border=6pt]{standalone}
\usepackage[T1]{fontenc}\usepackage{lmodern,amssymb}
\renewcommand{\familydefault}{\sfdefault}
\usetikzlibrary{positioning,arrows.meta,fit,shapes.geometric,calc,backgrounds}
\definecolor{navy}{HTML}{17365D}\definecolor{ice}{HTML}{EAF1F8}\definecolor{sand}{HTML}{FBF1DC}\definecolor{rose}{HTML}{FBE4E4}\definecolor{mint}{HTML}{E5F3E8}
\tikzset{every node/.style={font=\footnotesize},
 b/.style={draw=navy,fill=ice,rounded corners=2pt,align=center,minimum height=8mm,inner sep=4pt},
 h/.style={b,fill=sand}, r/.style={b,fill=rose}, ok/.style={b,fill=mint},
 g/.style={draw=navy,dashed,rounded corners=3pt,inner sep=6pt},
 a/.style={-{Stealth},draw=navy,thick}, f/.style={a,draw=red!70!black,dashed},
 l/.style={font=\scriptsize,fill=white,inner sep=1.5pt,align=center,text=navy},
 t/.style={font=\small\bfseries,text=navy}}
\begin{document}\begin{tikzpicture}
'''
F={}
# 1 prototype map
s=r'\node[t,anchor=west] at (-1.7,1.1){Core pipeline (genius-brain assumptions)};'
core=[('DualBrain',r'Brain-C + Brain-L\\gated loop','Advisory gear\\\\router sits here'),('StackAlign',r'Fail-closed Bash\\host gates and audit','Policy / fingerprint\\\\authority'),('5-Senses',r'Hopfield + expert\\systems memory','KnowledgeMemory\\\\port'),('LLM-models',r'Local model registry\\+ provenance','Artifact trust\\\\layer')]
for i,(n,d,rel) in enumerate(core):
    s+=rf'\node[b,text width=30mm,minimum height=18mm](c{i}) at ({i*4},0){{\textbf{{{n}}}\\{d}}};\node[h,text width=30mm,below=5mm of c{i}](p{i}){{{rel}}};\draw[a](c{i})--(p{i});'
s+=r'\node[t,anchor=west] at (-1.7,-3.3){Extreme OS / runtime bricks (CPU, bare metal, microVM)};'
br=[('Zero',r'115 KB bare-metal x86-64\\LLM kernel; Ring-3\\sandbox; self-healing',r'Closest agent OS;\\CPU only'),('Neuro-Silica / CPU',r'AArch64 functional\\simulator; research','Not a full OS'),('Silica /\\\\BRICKS-64-MicroVM',r'Defensive AArch64\\isolation + microVM','Per-model isolation'),('secure-llm',r'TEE-GPU; weight\\protection; five-plane\\architecture','Theoretical\\\\companion')]
for i,(n,d,note) in enumerate(br):
    s+=rf'\node[b,text width=30mm,minimum height=27mm](z{i}) at ({i*4},-5.2){{\textbf{{{n}}}\\[2pt]{d}}};\node[h,text width=30mm,minimum height=11mm,below=3mm of z{i}]{{{note}}};'
s+=r'\node[r,text width=145mm] at (6,-8.7){None of the bricks is a GCPU (GPU-resident agent OS). No GCPU source is included.};'
F['fig1_prototype_map']=s
# 2 core
F['fig2_core']=r'''
\node[h](op) at (0,0){Human operator / business request};
\node[b,text width=42mm](bc) at (-3.3,-2){\textbf{Brain-C}: analytical\\Authority and policy};
\node[b,text width=42mm](bl) at (3.3,-2){\textbf{Brain-L}: creative\\Multimodal candidate generation};
\node[b,text width=42mm](hm) at (0,-3.9){Hierarchical memory\\Evidence and provenance};
\node[t] (core) at (0,-.95){DualBrain shared intelligence core};
\node[g,fit=(core)(bc)(bl)(hm)](G){};
\draw[a](op)--(G.north);\draw[a,<->](bc)--node[l]{plan /\\candidate}(bl);
\draw[a,<->](bc.south)|-(hm.west);\draw[a,<->](bl.south)|-(hm.east);
\node[b,text width=44mm](ki) at (-5.5,-6.2){\textbf{Knowledge ingestion}\\PDF / docs / source code $\to$ OCR and PyMuPDF $\to$ vector paths and diagram clustering $\to$ SHA-256};
\node[b,text width=44mm](mi) at (0,-6.2){\textbf{Model intelligence}\\GLM integration + local LLM inference + PyTorch research $\to$ artifact and weight inspection};
\node[h,text width=44mm](rp) at (5.5,-6.2){\textbf{Remote prompt control plane}\\Signed versioned directives $\to$ signature / schema / policy check $\to$ flags and expiry $\to$ audit history};
\draw[a](ki.north)--(G.south-|ki.north);\draw[a](mi)--node[l]{model evidence}(G);\draw[a](rp.north)--(G.south-|rp.north);
\node[b,text width=30mm](ra) at (-6,-9){Research agent};
\node[b,text width=22mm](aa) at (-2.6,-9){Architecture agent};
\node[b,text width=20mm](ca) at (.4,-9){Coding agent};
\node[b,text width=20mm](co) at (3.3,-9){Compiler agent};
\node[b,text width=20mm](va) at (6.2,-9){Verification agent};
\foreach \x/\y in {ra/aa,aa/ca,ca/co,co/va}\draw[a](\x)--(\y);
\draw[f](va.north)--++(0,.7)-|node[l,pos=.25]{rejected: evidence + diagnostics}(ca.north);
\node[t](ae) at (-6,-8){Agentic engineering};
\node[b,text width=155mm](sa) at (0,-10.8){\textbf{StackAlign isolated execution}: KVM / microVM boundary $\to$ build environment $\to$ static analysis $\to$ dependency and artifact verification $\to$ automated tests};
\draw[a](ca)--(ca|-sa.north);
\node[ok,text width=155mm](fn) at (0,-12.4){\textbf{Five-Nines verified software}: reproducible build $\to$ artifact signing $\to$ human approval $\to$ controlled release};
\draw[a](sa)--node[l]{verified artifacts}(fn);
\draw[a](va.east)--++(.45,0)|-node[l,pos=.25]{pass}(fn.east);\node[l] at (5.5,-4.8){local policy overrides};'''
# 3 control + document
s=r'''\node[t] at (0,.9){Configuration authority (1 = highest)};'''
for i,(n,c) in enumerate([('1. Immutable local security policy','r'),('2. Approved operator policy','h'),('3. Authenticated signed remote directives','b'),('4. Agent-generated plans','b'),('5. Untrusted documents and content','b')]):
    s+=rf'\node[{c},text width=72mm](p{i}) at (0,{-i*1.15}){{{n}}};'
    if i: s+=rf'\draw[a](p{i-1})--(p{i});'
s+=r'\node[t] at (8,.9){Remote directive slots};\node[b,fill=white,align=left,text width=68mm,anchor=north](sl) at (8,.45){'
names=['directive\\_primary','tool\\_restraint','action\\_caution','response\\_style','feature\\_flags','rollout\\_window','coding\\_standards','research\\_policy','recovery\\_guidance','context\\_discipline','security\\_hardening','collaboration\\_style','efficiency','experimental\\_features']
s+=r'\\'.join(rf'{i+1}. \texttt{{agent\_{n}}}' for i,n in enumerate(names))+'};'
s+=r'\node[t] at (4,-6.6){Document intelligence pipeline};'
st=['PDF opening','Text extraction',r'Vector paths\\\texttt{get\_drawings()}',r'Diagrams\\\texttt{cluster\_drawings()}','Rendering\\\\PNG / SVG','Image extraction','OCR','SHA-256 provenance']
for i,n in enumerate(st):
    x=[-1,2.4,5.8,9.2][i%4] if i<4 else [9.2,5.8,2.4,-1][i-4]
    y=-7.6 if i<4 else -9.2
    s+=rf'\node[b,text width=28mm,minimum height=10mm](d{i}) at ({x},{y}){{{n}}};'
    if i: s+=rf'\draw[a](d{i-1})--(d{i});'
F['fig3_control_documents']=s
# 4 orchestration
s=r'''\node[b,text width=55mm](bc) at (-4.3,0){\textbf{Brain-C}: authority, planning, policy, approval\\Governance, strategy, human oversight};
\node[ok,text width=55mm](bl) at (4.3,0){\textbf{Brain-L}: research, candidates, tool execution\\Web search, analysis, code generation};
\draw[a,<->](bc)--node[l]{DualBrain\\orchestration}(bl);
\node[h,text width=140mm](mk) at (0,-2.1){\textbf{Marketing arm: server-side email}\\Campaign planning, segmentation, drafting, approved distribution, delivery tracking, response analysis, ROI\\Controls: consent and unsubscribe, suppression lists, SPF / DKIM / DMARC, rate limits, secret isolation};
\draw[a,<->](bc)--(bc|-mk.north);\draw[a,<->](bl)--(bl|-mk.north);'''
st=['1. User prompt /\\\\business goal','2. 5-Senses\\\\knowledge, memory','3. StackAlign\\\\isolated microVMs','4. Five-Nines\\\\compiler, build','5. Security\\\\gates','6. Signing and\\\\provenance','7. Human\\\\approval','8. Delivery']
for i,n in enumerate(st):
    x=[-6,-2,2,6][i%4] if i<4 else [6,2,-2,-6][i-4]
    y=-4.6 if i<4 else -6.6
    s+=rf'\node[b,text width=29mm,minimum height=11mm](s{i}) at ({x},{y}){{{n}}};'
    if i: s+=rf'\draw[a](s{i-1})--(s{i});'
s+=r'''\draw[a](mk.south)--++(0,-.35)-|(s0.north);
\draw[f](s5.south)--++(0,-.6)-|node[l,pos=.25]{reject, report and retry}($(s1.south west)+(-.2,-.2)$)--(s1.south west);
\node[b,fill=white,text width=160mm] at (0,-8.8){Cross-cutting: sandboxed execution and provenance; GDPR, CAN-SPAM and audit trails; Bricks OS, KVM, Firecracker; SHA-256 traceability};'''
F['fig4_orchestration']=s
# 5 trust chain
s=''
cols=[('DualBrain',r'Prompt, plan, propose\\[3pt]Reasoning\\Planning\\Candidate generation\\Human approval','b'),('5-Senses',r'Knowledge authority, model intake\\[3pt]Memory, evidence\\Truth status\\Artifact audit\\secure-llm Recipe 3.1 model inspection','b'),('StackAlign',r'Isolated research and execution\\[3pt]BRICKS-64-MicroVM\\KVM / Firecracker\\Jailer and seccomp\\Resource limits','ok'),('Five-Nines',r'Build, verify, package\\[3pt]Compiler\\Validation\\Reproducible builds\\Signed artifacts','b'),('Secure-LLM Protocol\\\\+ secure-llm',r'Policy, integrity, deployment\\[3pt]MCP-1 governance\\Weight protection\\Runtime verification\\Deployment approval','h')]
for i,(n,d,c) in enumerate(cols):
    s+=rf'\node[{c},text width=27mm,minimum height=50mm](k{i}) at ({i*3.45},0){{\textbf{{{n}}}\\[3pt]{d}}};'
    if i: s+=rf'\draw[a](k{i-1})--(k{i});'
s+=r'\node[t] at (6.9,-3.4){Security foundation (applies to every stage)};'
for i,n in enumerate(['Artifact verification\\\\hash + format','Isolation\\\\microVM + namespaces','Encryption\\\\AES-256-GCM','Audit logging\\\\append-only, hash-chained','Defense in depth\\\\5-Senses + BRICKS']):
    s+=rf'\node[b,text width=27mm,minimum height=12mm](q{i}) at ({i*3.45},-4.3){{{n}}};\draw[a](q{i})--(k{i});'
s+=r'''\node[ok,text width=120mm](hd) at (6.9,-6.2){\textbf{Human-approved delivery}\\Signed evidence bundle and approved company deployment};
\node[g,fit=(q0)(q4)](Q){};\draw[a](Q.south)--(hd);
\node[b,fill=white,text width=165mm] at (6.9,-7.7){Repositories: BRICKS-64-MicroVM (execution), secure-llm (model security), Secure-LLM-Construction-Protocol (policy, build), Cipherforge (orchestration), 5-Senses-{}-defensive-harness (validation)};'''
F['fig5_trust_chain']=s
# 6 self-correcting
F['fig6_self_correcting']=r'''
\node[b,text width=42mm](p) at (0,0){\textbf{1. User / company prompt}\\Requirements, intended use, constraints, target environment};
\node[ok,text width=42mm](m) at (6,0){\textbf{2. 5-Senses}\\Approved sources, plan, provenance, SHA-256};
\node[b,text width=42mm](sa) at (12,0){\textbf{3. StackAlign microVMs}\\Research and analysis: PyTorch models, DNA, neural networks};
\node[h,text width=42mm](fn) at (12,-3){\textbf{4. Five-Nines}\\Generate / modify code, compile, build artifacts};
\node[b,text width=42mm](gt) at (6,-3){\textbf{5. Gates}\\Static analysis, vulnerability scan, unit and fuzz tests, runtime tests};
\node[draw=navy,thick,diamond,fill=sand,aspect=1.6](d) at (0,-3){Pass?};
\node[ok,text width=42mm](sg) at (0,-6){\textbf{6. Signing and provenance}\\Hashes, build metadata, SLSA provenance};
\node[b,text width=42mm](hu) at (6,-6){\textbf{7. Human approval}\\Source, artifacts, findings, dependencies, licenses};
\node[ok,text width=42mm](dl) at (12,-6){\textbf{8. Company delivery}\\Deploy with full traceability};
\draw[a](p)--(m);\draw[a](m)--(sa);\draw[a](sa)--(fn);\draw[a](fn)--(gt);\draw[a](gt)--(d);
\draw[a](d)--node[l]{yes}(sg);\draw[a](sg)--(hu);\draw[a](hu)--(dl);
\node[r,text width=36mm](rr) at (0,-9){\textbf{Reject, report, retry}\\Findings to compiler; update plan};
\node[r,text width=42mm](rf) at (6,-9){\textbf{5-Senses records failure}\\Log evidence, adjust strategy};
\draw[f](d.west)--++(-1.7,0)node[l,pos=.6]{no}|-(rr.west);
\draw[f](rf)--(rr);
\draw[f](sa.east)--++(.5,0)|-node[l,pos=.75]{StackAlign failure}(rf.east);
\node[b,fill=white,text width=150mm] at (6,-10.6){Retries are bounded: after $N_{max}$ rejections the task stops and goes to a human.};'''
# 7 states
F['fig7_acceptance_states']=r'''
\node[b](o) at (0,0){OBSERVED};\node[b](c) at (3.3,0){CANDIDATE};\node[h](v) at (6.6,0){VALIDATED};\node[ok](p) at (9.9,0){APPROVED};\node[ok](q) at (13.2,0){RELEASED};
\node[r](x) at (5,-2.2){REJECTED};
\draw[a](o)--node[l,above=1mm]{propose}(c);\draw[a](c)--node[l,above=1mm]{gates pass}(v);\draw[a](v)--node[l,above=1mm]{human ok}(p);\draw[a](p)--node[l,above=1mm]{sign, ship}(q);
\draw[f](c)--node[l]{gate fail}(x);\draw[f](v)--node[l]{human deny}(x);'''
for n,body in F.items(): open(f'figures/src/{n}.tex','w').write(pre+body+'\n\\end{tikzpicture}\\end{document}\n')
