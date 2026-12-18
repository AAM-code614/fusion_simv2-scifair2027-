from data.datamodels import ReactorResults


def maximize_net_electric_power(results: ReactorResults):
    return -results.net_electric_power / 1e6

def maximize_fusion_to_electric_efficiency(
    results: ReactorResults
):
    return -results.fusion_to_electric_efficiency


def maximize_net_electric_power_density(
    results: ReactorResults
):
    return -results.net_electric_power_density / 1e3