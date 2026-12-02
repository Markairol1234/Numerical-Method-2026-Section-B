import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
import numpy as np

fig = plt.figure()
ax = fig.add_subplot(111, projection="3d")
m = Line3DCollection([[(0, 0, 0), (1, 1, 1)]], gid="fb_members")
ax.add_collection3d(m)
s = ax.scatter([0], [0], [0], gid="fb_nodes")
q = ax.quiver(0, 0, 0, 1, 1, 1, gid="fb_load_arrow")
t = ax.text(0, 0, 0, "hi", gid="fb_id_text")
p = ax.plot([0, 1], [0, 1], [0, 1], gid="fb_load_band")[0]
print("member gid", m.get_gid())
print("scatter gid", s.get_gid())
print("quiver gid", q.get_gid())
print("text gid", t.get_gid())
print("plot gid", p.get_gid())
print("quiver type", type(q).__name__)
print("member lw", repr(m.get_linewidth()))
m.set_linewidths(np.asarray(m.get_linewidths()) * 0.4)
print("member lw after", repr(m.get_linewidth()))
pane = ax.xaxis.pane
print("pane type", type(pane).__name__)
pane.set_rasterized(True)
print("pane rasterized", pane.get_rasterized())
m.set_rasterized(True)
print("member rasterized", m.get_rasterized())
# scatter offset count
print("scatter offsets", s.get_offsets().shape)
print("OK")
