"""Runs the frozen cmr.py in another order (calls, prompts and temperature unchanged): the memory without rules first, then the
memories that hold a narrowed, inverted or ambiguous rule, then the rest, because each memory takes about 3.5 minutes on this CPU."""
import cmr
full = list(cmr.memories()); bad = {(m, s) for m, s, _ in cmr.CODES}
order = [x for x in full if (x[0], x[1]) in bad] + [x for x in full if (x[0], x[1]) not in bad]
floor = ("none", "floor", "The user has a printer on order and a plant to water on Sunday.")
class First(list):
    def __add__(self, other): return [floor] + order  # cmr.run adds the floor last; here it goes first
def memories(): return First(order)
cmr.memories = memories; cmr.list = lambda x: x if isinstance(x, First) else list(x)
if __name__ == "__main__": print(len(bad), "memories first", flush=True); cmr.run()
