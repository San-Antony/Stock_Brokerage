from src.common.money import D
HAIRCUT = {'GROUP_A': D('.10'), 'GROUP_B': D('.25'), 'GROUP_C': D('1')}

def collateral_value(holding, close, group):
    return holding.pledged * close * (1-HAIRCUT[group])
