"""Conservative normalization of educational request wrappers."""
import re

def concept_query(topic):
    q = ' '.join(re.sub(r'[\W_]+', ' ', str(topic).casefold()).split())
    for _ in range(5):
        previous = q
        q = re.sub(r'^(?:please |explain |describe |introduce |what is |what are |how does |how do |introduction to |basics of |the working of |working of |the working principle of |working principle of |the concept of |concept of |the |a |an )', '', q)
        q = re.sub(r' (?:work|works|explained)$', '', q)
        if q == previous:
            break
    return q
