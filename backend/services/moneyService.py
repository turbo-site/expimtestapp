def calcMargin(profit_kop, revenue_kop):
    """
    Считает маржу от прибыли и выручки.

    @param {int} profit_kop
    @param {int} revenue_kop
    @returns {float|None}
    """
    if not revenue_kop:
        return None

    return round((profit_kop / revenue_kop) * 10000) / 100
