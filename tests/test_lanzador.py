"""Pruebas del lanzador, sin descargar datos ni instalar programas."""
import contextlib
import io
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import iniciar
from scripts import obtener_datos

class LanzadorTest(unittest.TestCase):
    def test_registro_y_error_real(self):
        with tempfile.TemporaryDirectory() as t, patch.object(iniciar,'RESULTS',Path(t)), contextlib.redirect_stdout(io.StringIO()):
            inf=iniciar.Informe('prueba')
            inf.ejecutar('correcto',[sys.executable,'-c','print("resultado de prueba")'])
            with self.assertRaises(RuntimeError): inf.ejecutar('incorrecto',[sys.executable,'-c','raise SystemExit(7)'])
            inf.cerrar('error','fallo deliberado')
            dato=json.loads(inf.base.with_suffix('.json').read_text(encoding='utf-8'))
            self.assertEqual(dato['estado'],'error')
            self.assertEqual([p['codigo_salida'] for p in dato['pasos']],[0,7])
            self.assertEqual([p['estado'] for p in dato['pasos']],['correcto','error'])
            self.assertIn('resultado de prueba',inf.base.with_suffix('.log').read_text(encoding='utf-8'))
    def test_faltan_locales(self):
        with tempfile.TemporaryDirectory() as t, patch.object(iniciar,'RESULTS',Path(t)):
            with self.assertRaisesRegex(RuntimeError,'Ejecute primero iniciar.py --todo'): iniciar.exigir_resultados_locales()
    def test_menu(self):
        with patch('builtins.input',side_effect=['99','3']),contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(iniciar.elegir(),'figuras')
        with patch('builtins.input',return_value='0'),contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(iniciar.elegir())
    def test_faltan_herramientas(self):
        with patch('shutil.which',return_value=None):
            with self.assertRaisesRegex(RuntimeError,'No se encuentran en PATH'): iniciar.herramientas(None)

    def test_descarga_verificada_y_reutilizacion(self):
        contenido=b'original de prueba'; nombre='prueba.zip'
        meta={nombre:{'bytes':len(contenido),'sha256':hashlib.sha256(contenido).hexdigest()}}
        with tempfile.TemporaryDirectory() as t, patch.object(obtener_datos,'ROOT',Path(t)), patch.object(obtener_datos,'META',meta), patch.object(obtener_datos,'URLS',{nombre:'https://example.invalid/prueba.zip'}), patch.object(sys,'argv',['obtener_datos.py','--descargar']), contextlib.redirect_stdout(io.StringIO()):
            with patch.object(obtener_datos.urllib.request,'urlopen',return_value=io.BytesIO(contenido)) as red:
                obtener_datos.main(); self.assertEqual(red.call_count,1)
                obtener_datos.main(); self.assertEqual(red.call_count,1)
            p=Path(t)/'data/raw'/nombre
            self.assertEqual(p.read_bytes(),contenido)
            p.write_bytes(b'alterado')
            with self.assertRaises(SystemExit): obtener_datos.main()
            self.assertEqual(p.read_bytes(),b'alterado')
            p.unlink()
            with patch.object(obtener_datos.urllib.request,'urlopen',return_value=io.BytesIO(b'alterado')):
                with self.assertRaises(ValueError): obtener_datos.main()
            self.assertFalse(p.exists()); self.assertFalse(p.with_name(nombre+'.part').exists())

if __name__=='__main__': unittest.main()
