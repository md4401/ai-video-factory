"""Portao de servicos pagos: nada pago roda sem estar em config.servicos_pagos_autorizados."""
from production.scripts.lib import log


def autorizado(servico, cfg):
    ok = servico in cfg.get("servicos_pagos_autorizados", [])
    if not ok:
        log.warning("servico pago '%s' NAO autorizado (adicione em config.servicos_pagos_autorizados para liberar)", servico)
    return ok
