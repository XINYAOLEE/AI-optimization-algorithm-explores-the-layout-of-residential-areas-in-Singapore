# Step 3: Helper functions

def index_of(a, lst):
    """Return the index of value a in list lst, or -1 if not found."""
    try:
        return lst.index(a)
    except ValueError:
        return -1

def sort_by_values(list1, values):
    """Sort list1 by the corresponding values in values and return the sorted list1."""
    paired = list(zip(list1, values))
    paired.sort(key=lambda x: x[1])
    return [x[0] for x in paired]
