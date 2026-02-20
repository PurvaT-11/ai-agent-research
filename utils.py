def compute_credibility(url: str):

    academic_domains = ["nature.com", "acm.org", "pmc", "arxiv"]
    industry_domains = ["ibm.com", "cacm.acm.org"]
    blog_domains = ["dataversity", "justia", "keymakr"]

    for d in academic_domains:
        if d in url:
            return 0.95

    for d in industry_domains:
        if d in url:
            return 0.85

    for d in blog_domains:
        if d in url:
            return 0.6

    if "reddit" in url:
        return 0.3

    return 0.5
