import app as modulo


def test_aplicacion_se_crea():
    assert modulo.app is not None


def test_pagina_inicio_responde():
    cliente = modulo.app.test_client()
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200


def test_pagina_inicio_muestra_clinica():
    cliente = modulo.app.test_client()
    respuesta = cliente.get("/")
    assert b"Huellitas" in respuesta.data