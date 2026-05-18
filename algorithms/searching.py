from typing import List


def compute_lps_array(pat: str) -> List[int]:
    """Compute the Longest Proper Prefix-Suffix array for the KMP algorithm."""
    m = len(pat)
    lps: List[int] = [0] * m
    length = 0
    i = 1
    while i < m:
        if pat[i] == pat[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length-1]
            else:
                lps[i] = 0
                i += 1
    return lps

def kmp_search(pat: str, txt: str) -> List[int]:
    """Return all start indices (case-insensitive) where pat occurs in txt using KMP."""
    # Case-insensitive search
    pat = pat.lower()
    txt = txt.lower()
    m = len(pat)
    n = len(txt)
    if m == 0 or n == 0:
        return []
    lps = compute_lps_array(pat)
    i = 0
    j = 0
    matches = []
    while i < n:
        if pat[j] == txt[i]:
            i += 1
            j += 1
        if j == m:
            matches.append(i - j)
            j = lps[j-1]
        elif i < n and pat[j] != txt[i]:
            if j != 0:
                j = lps[j-1]
            else:
                i += 1
    return matches
