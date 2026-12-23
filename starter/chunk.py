"""python chunk.py <ID> "<session label>" -> work/<ID>/chunk0k.md + p0k.txt"""
import sys, re, pipe
i, label = sys.argv[1], sys.argv[2]
t = pipe.rd(pipe.R/f'raw/{i}.md'); W = pipe.R/'work'/i
turns = re.split(r'(?=^## USER #)', t, flags=re.M)
chunks, cur = [], ''
for x in turns:
    if cur and len(cur) + len(x) > 27000: chunks.append(cur); cur = ''
    cur += x
chunks.append(cur)
c = pipe.CFG[i]
for k, ch in enumerate(chunks):
    pipe.wr(W/f'chunk0{k}.md', ch)
    pipe.wr(W/f'p0{k}.txt', f'''Read the file chunk0{k}.md (part of a real tutoring chat for UC Berkeley {c['course']} final review, session {label}; "USER #n" = the student). Write notes0{k}.md in English Markdown, at most 1500 words, nothing else:
## Knowledge points  (definitions, formulas with symbols explained, derivations in compact form)
## Student confusions & corrections  (cite USER #n; what was wrong, what the right idea is)
## Worked examples  (question + final answer, cite USER #n)
## Intuitions worth keeping  (one line each)
Only what is in this chunk. Do not invent. Keep math in LaTeX $...$.

Translate Chinese discussion into English. Also keep any reference to official HW/Discussion/Lecture items.
''')
print(len(chunks))
