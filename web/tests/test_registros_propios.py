"""Cada cuenta, también la de un admin, ve y modifica solo sus propios registros.
El rol admin gestiona cuentas, no los datos financieros de otros usuarios."""
import inspect

import pytest

from app import repositorio
from app.servicios import ErrorServicio, registros

ADMIN = 1


def test_la_consulta_usa_siempre_la_cuenta_propia(monkeypatch):
    pedidos = []
    monkeypatch.setattr(repositorio, "buscar_registros", lambda usuario_id, filtros: pedidos.append(usuario_id) or [])
    monkeypatch.setattr(repositorio, "categorias", lambda usuario_id: [])
    registros.consultar(ADMIN, registros.parsear_filtros())
    registros.csv_texto(ADMIN, registros.parsear_filtros())
    assert pedidos == [ADMIN, ADMIN]


def test_el_csv_no_incluye_datos_de_otras_cuentas(monkeypatch):
    monkeypatch.setattr(repositorio, "buscar_registros", lambda usuario_id, filtros: [])
    monkeypatch.setattr(repositorio, "categorias", lambda usuario_id: [])
    encabezado = registros.csv_texto(ADMIN, registros.parsear_filtros()).splitlines()[0]
    assert "Usuario" not in encabezado and "Nombre" not in encabezado


def test_no_se_abre_un_registro_ajeno(monkeypatch):
    monkeypatch.setattr(repositorio, "obtener_registro", lambda id_pago, usuario_id: None)
    monkeypatch.setattr(repositorio, "categorias", lambda usuario_id: [])
    with pytest.raises(ErrorServicio):
        registros.formulario(ADMIN, 99)


def test_no_se_modifica_un_registro_ajeno(monkeypatch):
    monkeypatch.setattr(repositorio, "actualizar_registro", lambda *a: 0)
    with pytest.raises(ErrorServicio):
        registros.actualizar(ADMIN, 99, "GASTO", "1000", "2026-12-01", None, "Prueba")


def test_el_admin_no_elimina_un_registro_ajeno(monkeypatch):
    monkeypatch.setattr(repositorio, "eliminar_pago", lambda id_pago, admin_id: False)
    with pytest.raises(ErrorServicio):
        registros.eliminar(ADMIN, True, 99)


def test_no_quedan_funciones_para_ver_o_editar_lo_ajeno():
    assert not hasattr(repositorio, "actualizar_registro_admin")
    assert not hasattr(repositorio, "dueno_registro")
    assert "usuario_id = :admin_id" in inspect.getsource(repositorio.eliminar_pago)
