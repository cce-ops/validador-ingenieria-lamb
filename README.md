# Validador Financiero y de Costes de Ingeniería (LAMB)

Migración de `cce-ops/validador-ingenieria` a la plantilla `lamb-tool-template`:
**Python 3.12 + FastAPI + Jinja2 + SQLite + LTI 1.1**, para integrarse en Atenea/Moodle.

## Funciones migradas (todas las de la web de Streamlit)

| Herramienta | Qué hace | Origen |
|-------------|----------|--------|
| 💶 PHD y Tarifa Final | PHD=(S+SS+OCD)/H, PHT=(1+δ)·α·PHD, tarifa sin/con IVA, desglose y autocertificación | `views/phd_tarifa.py` |
| 🏦 Préstamo Francés y TAE | Im=i/m, TAE=(1+i/m)^m−1, cuota, cuadro de amortización completo + fila TOTAL, gráfica y autocertificación | `views/prestamo_frances.py` |
| ⚖️ Punto de Equilibrio | Mu=p−cv, PE=CF/Mu, PE con beneficio objetivo, aviso de margen ≤0 y autocertificación | `views/punto_equilibrio.py` |
| 💰 Financiación y VAN | Cuota, cuadro, flujo neto, VAN sin/con préstamo, Δ VAN, TIR vs TIN, recomendación y gráfico comparativo | `views/financiacion.py` |
| 💰 Costes / Restaurante | PHD, δ, α, PHT, margen medio, PE diario, beneficio máximo (320 plazas), IS 25 %, PR y resumen | `views/restaurante.py` |

Todas mantienen la **autocertificación** (tolerancia ±0,01 € / ±0,01 pp) donde el original la tenía.

## Estructura

```
app/
├── main.py, config.py, db.py, sessions.py, settings_store.py, lamb_client.py
├── lti/validation.py, lti/outcomes.py     # LTI 1.1 (OAuth + grade passback)
├── routers/tools.py                       # páginas y endpoints (demo + LTI)
├── tools/calculations.py                  # lógica pura (5 herramientas)
├── static/*.js, style.css
└ templates/*.html                         # 5 herramientas + selector + admin
```

## Puesta en marcha

```bash
cp .env.example .env   # rellena ADMIN_USERNAME, ADMIN_PASSWORD, PUBLIC_BASE_URL
set -a; . .env; set +a
uvicorn app.main:app --host 127.0.0.1 --port 8080
```

Prueba sin LMS: `/demo/phd-tarifa`, `/demo/prestamo`, `/demo/punto-equilibrio`, `/demo/financiacion`, `/demo/restaurante`.

> Las rutas `/demo/*` son solo para desarrollo local; antes de integrar en Atenea se sustituyen por `/tools/*`.

## Licencia

GPL-3.0 (plantilla LAMB).
