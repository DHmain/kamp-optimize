"""S0-rolling용 소형 LSTM, N-BEATS, TFT 계열 회귀기."""
import torch
from torch import nn

class LSTMRegressor(nn.Module):
    def __init__(self):
        super().__init__(); self.lstm=nn.LSTM(1,16,batch_first=True); self.head=nn.Linear(16,1)
    def forward(self,x): return self.head(self.lstm(x.unsqueeze(-1))[0][:,-1]).squeeze(-1)

class NBeatsRegressor(nn.Module):
    def __init__(self):
        super().__init__(); self.net=nn.Sequential(nn.Linear(96,64),nn.ReLU(),nn.Linear(64,64),nn.ReLU(),nn.Linear(64,1))
    def forward(self,x): return self.net(x).squeeze(-1)

class TemporalFusionTransformerRegressor(nn.Module):
    def __init__(self):
        super().__init__(); self.embed=nn.Linear(1,16); self.attn=nn.MultiheadAttention(16,2,batch_first=True); self.gate=nn.Sequential(nn.Linear(16,16),nn.Sigmoid()); self.head=nn.Linear(16,1)
    def forward(self,x):
        z=self.embed(x.unsqueeze(-1)); a,_=self.attn(z,z,z,need_weights=False); z=z+a*self.gate(a); return self.head(z[:,-1]).squeeze(-1)
