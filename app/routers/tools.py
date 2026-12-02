"""Páginas y endpoints del Validador Financiero y de Costes de Ingeniería.

Cinco herramientas, cada una con su propia página y su endpoint de cálculo,
además de la autocertificación (comprobar los valores que pone el alumno).

Rutas:
  - /tools                       → selector de herramienta
  - /tools/phd-tarifa            → PHD, PHT y Tarifa Final (con/sin IVA)
  - /tools/prestamo              → Préstamo francés, cuadro de amortización y TAE
  - /tools/punto-equilibrio      → Punto de equilibrio clásico y con beneficio
  - /tools/financiacion          → Financiación y VAN con préstamo
  - /tools/restaurante           → Costes de ingeniería / Restaurante Can Magarola

Las rutas /demo/* equivalentes permiten probar sin LMS (solo desarrollo local).
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from .. import sessions
from ..tools import calculations as calc

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

PAGINAS = {
    "phd-tarifa": "phd_tarifa.html",
    "prestamo": "prestamo.html",
    "punto-equilibrio": "punto_equilibrio.html",
    "financiacion": "financiacion.html",
    "restaurante": "restaurante.html",
}


def _ctx(request: Request, pagina: str, demo: bool = False) -> dict:
    token = "demo" if demo else sessions.resolve_session(request)["token"]
    instructor = True if demo else bool(sessions.resolve_session(request)["is_instructor"])
    return {"session_token": token, "is_instructor": instructor, "pagina": pagina}


# ---------------------------------------------------------------------------
# Selector
# ---------------------------------------------------------------------------

@router.get("/tools", response_class=HTMLResponse)
def tools_selector(request: Request):
    return templates.TemplateResponse(request, "tools_selector.html", _ctx(request, "selector"))


# --------------------------- Páginas demo ----------------------------------

@router.get("/demo/phd-tarifa", response_class=HTMLResponse)
def demo_phd(request: Request):
    return templates.TemplateResponse(request, "phd_tarifa.html", _ctx(request, "phd-tarifa", True))

@router.get("/demo/prestamo", response_class=HTMLResponse)
def demo_prestamo(request: Request):
    return templates.TemplateResponse(request, "prestamo.html", _ctx(request, "prestamo", True))

@router.get("/demo/punto-equilibrio", response_class=HTMLResponse)
def demo_pe(request: Request):
    return templates.TemplateResponse(request, "punto_equilibrio.html", _ctx(request, "punto-equilibrio", True))

@router.get("/demo/financiacion", response_class=HTMLResponse)
def demo_fin(request: Request):
    return templates.TemplateResponse(request, "financiacion.html", _ctx(request, "financiacion", True))

@router.get("/demo/restaurante", response_class=HTMLResponse)
def demo_rest(request: Request):
    return templates.TemplateResponse(request, "restaurante.html", _ctx(request, "restaurante", True))


# --------------------------- Páginas LTI -----------------------------------

@router.get("/tools/phd-tarifa", response_class=HTMLResponse)
def pagina_phd(request: Request):
    return templates.TemplateResponse(request, "phd_tarifa.html", _ctx(request, "phd-tarifa"))

@router.get("/tools/prestamo", response_class=HTMLResponse)
def pagina_prestamo(request: Request):
    return templates.TemplateResponse(request, "prestamo.html", _ctx(request, "prestamo"))

@router.get("/tools/punto-equilibrio", response_class=HTMLResponse)
def pagina_pe(request: Request):
    return templates.TemplateResponse(request, "punto_equilibrio.html", _ctx(request, "punto-equilibrio"))

@router.get("/tools/financiacion", response_class=HTMLResponse)
def pagina_fin(request: Request):
    return templates.TemplateResponse(request, "financiacion.html", _ctx(request, "financiacion"))

@router.get("/tools/restaurante", response_class=HTMLResponse)
def pagina_rest(request: Request):
    return templates.TemplateResponse(request, "restaurante.html", _ctx(request, "restaurante"))


# ===========================================================================
# Endpoints de cálculo (demo)
# ===========================================================================

@router.post("/demo/phd-tarifa/calcular")
async def demo_phd_calcular(request: Request):
    b = await request.json()
    res = calc.calcular_phd_tarifa(
        float(b.get("S", 0)), float(b.get("ss_pct", 0)), float(b.get("ocd", 0)),
        float(b.get("h", 1)) or 1, float(b.get("alfa", 1)), float(b.get("delta", 0)),
        float(b.get("m", 0)), float(b.get("tis", 0)), float(b.get("iva", 0)),
    )
    res["certificacion"] = calc.certificar_phd_tarifa(res, b.get("usuario", {}))
    return JSONResponse(res)

@router.post("/demo/prestamo/calcular")
async def demo_prestamo_calcular(request: Request):
    b = await request.json()
    res = calc.calcular_prestamo(
        float(b.get("c0", 0)), float(b.get("tin", 0)), int(b.get("m", 12)), float(b.get("anos", 0)),
    )
    res["certificacion"] = calc.certificar_prestamo(res, b.get("usuario", {}))
    return JSONResponse(res)

@router.post("/demo/punto-equilibrio/calcular")
async def demo_pe_calcular(request: Request):
    b = await request.json()
    res = calc.calcular_punto_equilibrio(
        float(b.get("cf", 0)), float(b.get("p", 0)), float(b.get("cv", 0)), float(b.get("bo", 0)),
    )
    res["certificacion"] = calc.certificar_punto_equilibrio(res, b.get("usuario", {}))
    return JSONResponse(res)

@router.post("/demo/financiacion/calcular")
async def demo_fin_calcular(request: Request):
    b = await request.json()
    res = calc.calcular_financiacion(
        float(b.get("c0", 0)), float(b.get("tin", 0)), int(b.get("n_anios", 1)),
        float(b.get("tmar", 0)), float(b.get("flujo_anual", 0)), int(b.get("anios_op", 1)),
    )
    return JSONResponse(res)

@router.post("/demo/restaurante/calcular")
async def demo_rest_calcular(request: Request):
    b = await request.json()
    res = calc.calcular_restaurante(b)
    return JSONResponse(res)


# ===========================================================================
# Endpoints de cálculo (LTI / producción)
# ===========================================================================

@router.post("/tools/phd-tarifa/calcular")
async def phd_calcular(request: Request):
    sessions.resolve_session(request)
    b = await request.json()
    res = calc.calcular_phd_tarifa(
        float(b.get("S", 0)), float(b.get("ss_pct", 0)), float(b.get("ocd", 0)),
        float(b.get("h", 1)) or 1, float(b.get("alfa", 1)), float(b.get("delta", 0)),
        float(b.get("m", 0)), float(b.get("tis", 0)), float(b.get("iva", 0)),
    )
    res["certificacion"] = calc.certificar_phd_tarifa(res, b.get("usuario", {}))
    return JSONResponse(res)

@router.post("/tools/prestamo/calcular")
async def prestamo_calcular(request: Request):
    sessions.resolve_session(request)
    b = await request.json()
    res = calc.calcular_prestamo(
        float(b.get("c0", 0)), float(b.get("tin", 0)), int(b.get("m", 12)), float(b.get("anos", 0)),
    )
    res["certificacion"] = calc.certificar_prestamo(res, b.get("usuario", {}))
    return JSONResponse(res)

@router.post("/tools/punto-equilibrio/calcular")
async def pe_calcular(request: Request):
    sessions.resolve_session(request)
    b = await request.json()
    res = calc.calcular_punto_equilibrio(
        float(b.get("cf", 0)), float(b.get("p", 0)), float(b.get("cv", 0)), float(b.get("bo", 0)),
    )
    res["certificacion"] = calc.certificar_punto_equilibrio(res, b.get("usuario", {}))
    return JSONResponse(res)

@router.post("/tools/financiacion/calcular")
async def fin_calcular(request: Request):
    sessions.resolve_session(request)
    b = await request.json()
    res = calc.calcular_financiacion(
        float(b.get("c0", 0)), float(b.get("tin", 0)), int(b.get("n_anios", 1)),
        float(b.get("tmar", 0)), float(b.get("flujo_anual", 0)), int(b.get("anios_op", 1)),
    )
    return JSONResponse(res)

@router.post("/tools/restaurante/calcular")
async def rest_calcular(request: Request):
    sessions.resolve_session(request)
    b = await request.json()
    return JSONResponse(calc.calcular_restaurante(b))
