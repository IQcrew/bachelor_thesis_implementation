"""The measures of the static graph inputs and how they are summarised: the columns they make."""
from statistics import median

MEASURES = ("distance", "tree_size", "max_outdegree", "paths", "interface_paths")
SUMMARIES = (("min", min), ("median", median), ("max", max))
