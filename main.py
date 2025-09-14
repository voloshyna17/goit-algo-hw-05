#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Домашнє завдання (GOIT): порівняння алгоритмів пошуку підрядка
Алгоритми: Боєра–Мура, Кнута–Морріса–Пратта (KMP), Рабіна–Карпа
"""

import sys, os, json, statistics, timeit, random

# -----------------------------
# Реалізації алгоритмів
# -----------------------------
def kmp_search(text, pattern):
    if pattern == "":
        return list(range(len(text) + 1))
    pi = [0] * len(pattern)
    j = 0
    for i in range(1, len(pattern)):
        while j > 0 and pattern[i] != pattern[j]:
            j = pi[j - 1]
        if pattern[i] == pattern[j]:
            j += 1
            pi[i] = j
    res, j = [], 0
    for i in range(len(text)):
        while j > 0 and text[i] != pattern[j]:
            j = pi[j - 1]
        if text[i] == pattern[j]:
            j += 1
        if j == len(pattern):
            res.append(i - j + 1)
            j = pi[j - 1]
    return res

def rabin_karp_search(text, pattern, base=256, mod=10**9+7):
    n, m = len(text), len(pattern)
    if m == 0: return list(range(n + 1))
    if m > n: return []
    h = pow(base, m - 1, mod)
    p_hash = t_hash = 0
    for i in range(m):
        p_hash = (p_hash * base + ord(pattern[i])) % mod
        t_hash = (t_hash * base + ord(text[i])) % mod
    res = []
    for s in range(n - m + 1):
        if p_hash == t_hash and text[s:s+m] == pattern:
            res.append(s)
        if s < n - m:
            t_hash = (t_hash - ord(text[s]) * h) % mod
            t_hash = (t_hash * base + ord(text[s+m])) % mod
            t_hash = (t_hash + mod) % mod
    return res

def boyer_moore_search(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0: return list(range(n + 1))
    if m > n: return []
    bad = {c: i for i, c in enumerate(pattern)}
    def good_suffix_table(p):
        m = len(p)
        suff = [0]*m
        suff[m-1] = m
        g, f = m-1, 0
        for i in range(m-2,-1,-1):
            if i>g and suff[i+m-1-f]<i-g: suff[i]=suff[i+m-1-f]
            else:
                if i<g: g=i
                f=i
                while g>=0 and p[g]==p[g+m-1-f]: g-=1
                suff[i]=f-g
        gs=[m]*m; j=0
        for i in range(m-1,-1,-1):
            if suff[i]==i+1:
                while j<m-1-i:
                    if gs[j]==m: gs[j]=m-1-i
                    j+=1
        for i in range(m-1): gs[m-1-suff[i]]=m-1-i
        return gs
    gs=good_suffix_table(pattern)
    res=[]; s=0
    while s<=n-m:
        j=m-1
        while j>=0 and pattern[j]==text[s+j]: j-=1
        if j<0:
            res.append(s); s+=gs[0] if m>1 else 1
        else:
            bc=j-bad.get(text[s+j],-1)
            s+=max(1,max(bc,gs[j]))
    return res

ALGOS = {
    "Boyer-Moore": boyer_moore_search,
    "Knuth-Morris-Pratt": kmp_search,
    "Rabin-Karp": rabin_karp_search,
}

# -----------------------------
# Бенчмарк
# -----------------------------
def pick_patterns(text):
    n = len(text)
    if n < 200:
        exist = text
    else:
        start = max(0, n//2 - 200)
        end = min(n, n//2 + 200)
        window = text[start:end]
        L = random.randint(16, min(64, len(window)))
        i = random.randint(0, len(window)-L)
        exist = window[i:i+L]
    fake = exist[::-1] + "§"
    if fake in text: fake += "¤"
    return exist, fake

def benchmark(text, name, repeats=5):
    exist, fake = pick_patterns(text)
    results = {}
    for pat, label in [(exist,"existing"),(fake,"fake")]:
        for aname, func in ALGOS.items():
            timer = timeit.Timer(lambda f=func,t=text,p=pat: f(t,p))
            times = timer.repeat(repeat=repeats, number=1)
            results.setdefault(aname,[]).append(min(times))
    best_algo = min(results.items(), key=lambda kv: statistics.mean(kv[1]))[0]
    return best_algo, results, (exist, fake)

def load(fn): return open(fn,"r",encoding="utf-8",errors="ignore").read()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GOIT HW: порівняння алгоритмів пошуку підрядка
Алгоритми: Боєр–Мур, Кнут–Морріс–Пратт (KMP), Рабін–Карп
"""

import sys, os, json, statistics, timeit, random

# ---------- Алгоритми ----------
def kmp_search(text, pattern):
    if pattern == "": return list(range(len(text)+1))
    pi = [0]*len(pattern); j=0
    for i in range(1,len(pattern)):
        while j>0 and pattern[i]!=pattern[j]: j = pi[j-1]
        if pattern[i]==pattern[j]: j+=1; pi[i]=j
    res=[]; j=0
    for i in range(len(text)):
        while j>0 and text[i]!=pattern[j]: j=pi[j-1]
        if text[i]==pattern[j]: j+=1
        if j==len(pattern): res.append(i-j+1); j=pi[j-1]
    return res

def rabin_karp_search(text, pattern, base=256, mod=10**9+7):
    n,m=len(text),len(pattern)
    if m==0: return list(range(n+1))
    if m>n: return []
    h=pow(base,m-1,mod); p_hash=t_hash=0
    for i in range(m):
        p_hash=(p_hash*base+ord(pattern[i]))%mod
        t_hash=(t_hash*base+ord(text[i]))%mod
    res=[]
    for s in range(n-m+1):
        if p_hash==t_hash and text[s:s+m]==pattern: res.append(s)
        if s<n-m:
            t_hash=(t_hash-ord(text[s])*h)%mod
            t_hash=(t_hash*base+ord(text[s+m]))%mod
            t_hash=(t_hash+mod)%mod
    return res

def boyer_moore_search(text, pattern):
    n,m=len(text),len(pattern)
    if m==0: return list(range(n+1))
    if m>n: return []
    bad={c:i for i,c in enumerate(pattern)}

    def good_suffix_table(p):
        m=len(p); suff=[0]*m; suff[m-1]=m; g=m-1; f=0
        for i in range(m-2,-1,-1):
            if i>g and suff[i+m-1-f]<i-g: suff[i]=suff[i+m-1-f]
            else:
                if i<g: g=i
                f=i
                while g>=0 and p[g]==p[g+m-1-f]: g-=1
                suff[i]=f-g
        gs=[m]*m; j=0
        for i in range(m-1,-1,-1):
            if suff[i]==i+1:
                while j<m-1-i:
                    if gs[j]==m: gs[j]=m-1-i
                    j+=1
        for i in range(m-1): gs[m-1-suff[i]]=m-1-i
        return gs

    gs=good_suffix_table(pattern)
    res=[]; s=0
    while s<=n-m:
        j=m-1
        while j>=0 and pattern[j]==text[s+j]: j-=1
        if j<0:
            res.append(s); s+=gs[0] if m>1 else 1
        else:
            bc=j-bad.get(text[s+j],-1)
            s+=max(1, max(bc, gs[j]))
    return res

ALGOS={
    "Boyer-Moore": boyer_moore_search,
    "Knuth-Morris-Pratt": kmp_search,
    "Rabin-Karp": rabin_karp_search,
}

# ---------- Утиліти ----------
def pick_patterns(text):
    n=len(text)
    if n<200:
        exist=text
    else:
        start=max(0,n//2-200); end=min(n,n//2+200)
        window=text[start:end]
        L=random.randint(16, min(64, len(window)))
        i=random.randint(0, len(window)-L)
        exist=window[i:i+L]
    fake=exist[::-1]+"§"
    if fake in text: fake+="¤"
    return exist, fake

def benchmark(text, name, repeats=5):
    exist,fake=pick_patterns(text)
    results={}
    for pat in (exist, fake):
        for aname, func in ALGOS.items():
            timer=timeit.Timer(lambda f=func,t=text,p=pat: f(t,p))
            times=timer.repeat(repeat=repeats, number=1)
            results.setdefault(aname,[]).append(min(times))
    best_algo=min(results.items(), key=lambda kv: statistics.mean(kv[1]))[0]
    return best_algo, results, (exist,fake)

def load(fn): 
    return open(fn,"r",encoding="utf-8",errors="ignore").read()

# ---------- Головна ----------
def main():
    # 1) Шляхи до файлів
    defaults=["article1.txt","article2.txt"]
    if len(sys.argv)<3 and all(os.path.exists(p) for p in defaults):
        paths=defaults
    else:
        if len(sys.argv)<3:
            print("Використання: python main.py article1.txt article2.txt")
            sys.exit(1)
        paths=sys.argv[1:3]

    texts=[load(p) for p in paths]
    names=[os.path.basename(p) for p in paths]

    # 2) По кожному тексту
    summaries=[]  # (name, best, results, (exist,fake))
    for t,n in zip(texts,names):
        best,res,pats=benchmark(t,n,repeats=7)
        print("Файл",n,"→ найшвидший:",best)
        for algo, vals in res.items():
            print(" ",algo,"середній час:", statistics.mean(vals))
        summaries.append((n,best,res,pats))

    # 3) Загальний підсумок
    overall={}
    for algo in ALGOS:
        vals=[statistics.mean(r[2][algo]) for r in summaries]
        overall[algo]=statistics.mean(vals)
    overall_fastest=min(overall.items(), key=lambda kv: kv[1])[0]
    print("\nУ цілому найшвидший:", overall_fastest)

    # 4) Звіт results.md
    def md_row(cols): return "| " + " | ".join(cols) + " |"
    lines=[]
    lines.append("# Порівняння алгоритмів пошуку підрядка\n")
    lines.append("Алгоритми: **Боєр–Мур**, **Кнут–Морріс–Пратт**, **Рабін–Карп**.")
    lines.append("Замір: `timeit.repeat`, метрика — середній час (сек).\n")

    for name,best,res,pats in summaries:
        exist,fake=pats
        lines.append(f"## {name}\n")
        lines.append("**Існуючий підрядок (фрагмент):**\n```")
        lines.append(exist[:300] + ("..." if len(exist)>300 else ""))
        lines.append("```\n**Вигаданий підрядок (фрагмент):**\n```")
        lines.append(fake[:300] + ("..." if len(fake)>300 else ""))
        lines.append("```\n")
        lines.append(md_row(["Алгоритм","Середній час, сек"]))
        lines.append(md_row(["---","---"]))
        for algo in ALGOS:
            lines.append(md_row([algo, f"{statistics.mean(res[algo]):.6f}"]))
        lines.append(f"\n**Найшвидший для тексту:** {best}\n")

    lines.append("## Загальний підсумок\n")
    lines.append(md_row(["Алгоритм","Середній час по двох текстах, сек"]))
    lines.append(md_row(["---","---"]))
    for algo,v in overall.items():
        lines.append(md_row([algo, f"{v:.6f}"]))
    lines.append(f"\n**Найшвидший в цілому:** {overall_fastest}\n")

    with open("results.md","w",encoding="utf-8") as f:
        f.write("\n".join(lines))

    # (опціонально) сирі дані
    with open("results.json","w",encoding="utf-8") as f:
        json.dump({
            "files":[names],
            "overall": overall,
            "overall_fastest": overall_fastest
        }, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()