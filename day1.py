import sys
from collections import Counter
import math

with open(sys.argv[1]) as f:
    counts = Counter(int(x) for x in f.readlines())
    most_common_ids = [key for (key, _) in counts.most_common(3)]
    least_common_ids = [key for (key, _) in counts.most_common()[-3:]]
    print("Part 1:", math.prod(most_common_ids))
    print("Part 2:", math.prod(least_common_ids))
