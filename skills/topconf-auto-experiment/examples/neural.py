"""Tiny PyTorch regression example. Requires torch on the training host."""
import json
import sys
from pathlib import Path

import torch
from torch import nn

cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
torch.manual_seed(cfg["seed"])
device, p = cfg["device"], cfg["params"]
x = torch.linspace(-1, 1, 21, device=device).reshape(-1, 1)
dev = torch.tensor([[-0.85], [0.65]], device=device)
model = nn.Sequential(nn.Linear(1, 16, bias=p["bias"]), nn.Tanh(),
                      nn.Linear(16, 1, bias=p["bias"])).to(device)
opt = torch.optim.Adam(model.parameters(), lr=0.03)
for _ in range(p["steps"]):
    opt.zero_grad()
    loss = (model(x) - (1 + 2 * x.square())).square().mean()
    loss.backward()
    opt.step()

model.eval()
with torch.no_grad():
    mse = (model(dev) - (1 + 2 * dev.square())).square().mean().item()
torch.save(model.state_dict(), "weights.pt")
Path(sys.argv[2]).write_text(json.dumps({"metrics": {"mse": mse}}), encoding="utf-8")
