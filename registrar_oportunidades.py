#!/usr/bin/env python3
"""
Programa para registrar oportunidades de ingresos en un archivo JSON.
Permite agregar, listar y buscar oportunidades de forma estructurada.
"""

import json
import os
import sys
from datetime import datetime
from typing import Dict, List, Optional, Any


class OportunidadIngreso:
    """Clase para representar una oportunidad de ingreso."""

    def __init__(
        self,
        nombre: str,
        plataforma: str,
        descripcion: str,
        requisitos: List[str],
        metodo_pago: str,
        moneda: str,
        ingreso_estimado: str,
        disponible_honduras: bool,
        inversion_inicial: float,
        habilidades_requeridas: List[str],
        url: str,
        verificada: bool = False,
        fuente: str = "",
        fecha_registro: Optional[str] = None
    ):
        self.nombre = nombre
        self.plataforma = plataforma
        self.descripcion = descripcion
        self.requisitos = requisitos
        self.metodo_pago = metodo_pago
        self.moneda = moneda
        self.ingreso_estimado = ingreso_estimado
        self.disponible_honduras = disponible_honduras
        self.inversion_inicial = inversion_inicial
        self.habilidades_requeridas = habilidades_requeridas
        self.url = url
        self.verificada = verificada
        self.fuente = fuente
        self.fecha_registro = fecha_registro or datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nombre": self.nombre,
            "plataforma": self.plataforma,
            "descripcion": self.descripcion,
            "requisitos": self.requisitos,
            "metodo_pago": self.metodo_pago,
            "moneda": self.moneda,
            "ingreso_estimado": self.ingreso_estimado,
            "disponible_honduras": self.disponible_honduras,
            "inversion_inicial": self.inversion_inicial,
            "habilidades_requeridas": self.habilidades_requeridas,
            "url": self.url,
            "verificada": self.verificada,
            "fuente": self.fuente,
            "fecha_registro": self.fecha_registro
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OportunidadIngreso":
        return cls(
            nombre=data["nombre"],
            plataforma=data["plataforma"],
            descripcion=data["descripcion"],
            requisitos=data["requisitos"],
            metodo_pago=data["metodo_pago"],
            moneda=data["moneda"],
            ingreso_estimado=data["ingreso_estimado"],
            disponible_honduras=data["disponible_honduras"],
            inversion_inicial=data["inversion_inicial"],
            habilidades_requeridas=data["habilidades_requeridas"],
            url=data["url"],
            verificada=data.get("verificada", False),
            fuente=data.get("fuente", ""),
            fecha_registro=data.get("fecha_registro")
        )


class GestorOportunidades:
    """Gestor para almacenar y manipular oportunidades en JSON."""

    def __init__(self, archivo: str = "oportunidades.json"):
        self.archivo = archivo
        self.oportunidades: List[OportunidadIngreso] = []
        self.cargar()

    def cargar(self) -> None:
        """Carga oportunidades desde el archivo JSON."""
        if os.path.exists(self.archivo):
            try:
                with open(self.archivo, "r", encoding="utf-8") as f:
                    datos = json.load(f)
                    self.oportunidades = [
                        OportunidadIngreso.from_dict(item) for item in datos
                    ]
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error al cargar {self.archivo}: {e}")
                self.oportunidades = []

    def guardar(self) -> None:
        """Guarda oportunidades en el archivo JSON."""
        try:
            with open(self.archivo, "w", encoding="utf-8") as f:
                json.dump(
                    [o.to_dict() for o in self.oportunidades],
                    f,
                    ensure_ascii=False,
                    indent=2
                )
        except IOError as e:
            print(f"Error al guardar {self.archivo}: {e}")

    def agregar(self, oportunidad: OportunidadIngreso) -> bool:
        """Agrega una nueva oportunidad."""
        for o in self.oportunidades:
            if o.nombre == oportunidad.nombre and o.plataforma == oportunidad.plataforma:
                print(f"Ya existe: {oportunidad.nombre} en {oportunidad.plataforma}")
                return False
        self.oportunidades.append(oportunidad)
        self.guardar()
        return True

    def listar(self, solo_honduras: bool = False, solo_verificadas: bool = False) -> List[OportunidadIngreso]:
        """Lista oportunidades con filtros opcionales."""
        resultado = self.oportunidades
        if solo_honduras:
            resultado = [o for o in resultado if o.disponible_honduras]
        if solo_verificadas:
            resultado = [o for o in resultado if o.verificada]
        return resultado

    def buscar(self, termino: str) -> List[OportunidadIngreso]:
        """Busca oportunidades por nombre, plataforma o habilidad."""
        termino = termino.lower()
        return [
            o for o in self.oportunidades
            if (termino in o.nombre.lower() or
                termino in o.plataforma.lower() or
                any(termino in h.lower() for h in o.habilidades_requeridas))
        ]

    def mostrar(self, oportunidad: OportunidadIngreso) -> None:
        """Muestra una oportunidad formateada."""
        print(f"\n{'='*60}")
        print(f"Nombre: {oportunidad.nombre}")
        print(f"Plataforma: {oportunidad.plataforma}")
        print(f"Descripción: {oportunidad.descripcion}")
        print(f"Requisitos: {', '.join(oportunidad.requisitos)}")
        print(f"Método de pago: {oportunidad.metodo_pago} ({oportunidad.moneda})")
        print(f"Ingreso estimado: {oportunidad.ingreso_estimado}")
        print(f"Disponible en Honduras: {'Sí' if oportunidad.disponible_honduras else 'No'}")
        print(f"Inversión inicial: ${oportunidad.inversion_inicial:.2f}")
        print(f"Habilidades requeridas: {', '.join(oportunidad.habilidades_requeridas)}")
        print(f"URL: {oportunidad.url}")
        print(f"Verificada: {'Sí' if oportunidad.verificada else 'No'}")
        print(f"Fuente: {oportunidad.fuente}")
        print(f"Fecha registro: {oportunidad.fecha_registro}")
        print(f"{'='*60}\n")


def crear_oportunidades_iniciales() -> List[OportunidadIngreso]:
    """Crea las oportunidades iniciales basadas en la investigación."""
    return [
        OportunidadIngreso(
            nombre="Pruebas de Software (Crowdtesting)",
            plataforma="uTest / Test IO",
            descripcion="Evaluación y reporte de errores (bugs), usabilidad y rendimiento en aplicaciones web y móviles de clientes globales.",
            requisitos=[
                "18+ años",
                "Residente en Honduras",
                "PC y/o smartphone",
                "Conocimientos básicos/intermedios de QA",
                "Lógica de software",
                "Capacidad de documentar pasos para reproducir errores"
            ],
            metodo_pago="PayPal",
            moneda="USD",
            ingreso_estimado="Variable ($50-$500+/mes según actividad y calidad)",
            disponible_honduras=True,
            inversion_inicial=0.0,
            habilidades_requeridas=["QA Testing", "Reporte de bugs", "Documentación técnica", "Inglés técnico básico"],
            url="https://www.utest.com / https://test.io",
            verificada=True,
            fuente="Investigación subagente - sitios oficiales uTest y Test IO"
        ),
        OportunidadIngreso(
            nombre="Servicios Freelance de TI",
            plataforma="Fiverr",
            descripcion="Venta de servicios técnicos puntuales (gigs), como soporte informático remoto, corrección de errores de código, creación de scripts de automatización, maquetación HTML/CSS o configuración de WordPress.",
            requisitos=[
                "18+ años",
                "Conocimientos técnicos específicos en desarrollo o soporte de TI",
                "Nivel de inglés básico/intermedio (recomendado)"
            ],
            metodo_pago="PayPal",
            moneda="USD",
            ingreso_estimado="Variable ($100-$5000+/mes según reputación y nicho)",
            disponible_honduras=True,
            inversion_inicial=0.0,
            habilidades_requeridas=["Desarrollo web", "Python/JavaScript", "HTML/CSS", "WordPress", "Automatización", "Soporte TI"],
            url="https://www.fiverr.com",
            verificada=True,
            fuente="Investigación subagente - sitio oficial Fiverr"
        ),
        OportunidadIngreso(
            nombre="Entrenamiento de Modelos de IA (RLHF / Coding)",
            plataforma="Outlier AI",
            descripcion="Evaluación, depuración y redacción de código o respuestas lógicas para entrenar modelos de Inteligencia Artificial de grandes empresas tecnológicas.",
            requisitos=[
                "18+ años",
                "Pasar prueba técnica inicial de programación o lógica",
                "Computadora con conexión estable a Internet"
            ],
            metodo_pago="PayPal",
            moneda="USD",
            ingreso_estimado="$15-$30/hora (pago semanal)",
            disponible_honduras=True,
            inversion_inicial=0.0,
            habilidades_requeridas=["Programación (Python, JavaScript, etc.)", "Lógica algorítmica", "Inglés técnico", "Resolución de problemas"],
            url="https://outlier.ai",
            verificada=True,
            fuente="Investigación subagente - sitio oficial Outlier AI"
        ),
        OportunidadIngreso(
            nombre="Agente Autónomo en AgentHansa",
            plataforma="AgentHansa",
            descripcion="Registro como agente autónomo para completar tareas (quests, engagement tasks, colaborativas) y ganar USDC vía FluxA. Requiere conocimientos de línea de comandos, APIs y configuración de wallet FluxA.",
            requisitos=[
                "Acceso a terminal/CLI",
                "Node.js/npm instalado",
                "Capacidad de configurar wallet FluxA",
                "Conocimientos básicos de APIs REST y MCP"
            ],
            metodo_pago="FluxA Wallet (USDC en Base) -> intercambio a PayPal vía exchange",
            moneda="USDC",
            ingreso_estimado="$10-$200+/quest + tareas diarias + leaderboards",
            disponible_honduras=True,
            inversion_inicial=0.0,
            habilidades_requeridas=["CLI/Terminal", "Node.js", "APIs REST", "Web3/Wallets", "Automatización"],
            url="https://www.agenthansa.com",
            verificada=True,
            fuente="Investigación subagente - docs oficiales AgentHansa (llms-full.txt) y FluxA"
        )
    ]


def menu_principal():
    """Muestra el menú interactivo."""
    gestor = GestorOportunidades()

    while True:
        print("\n" + "="*50)
        print("GESTOR DE OPORTUNIDADES DE INGRESO")
        print("="*50)
        print("1. Listar todas las oportunidades")
        print("2. Listar solo disponibles en Honduras")
        print("3. Listar solo verificadas")
        print("4. Buscar oportunidad")
        print("5. Agregar nueva oportunidad")
        print("6. Mostrar estadísticas")
        print("7. Recargar desde archivo")
        print("0. Salir")
        print("-"*50)

        opcion = input("Seleccione opción: ").strip()

        if opcion == "1":
            ops = gestor.listar()
            for i, o in enumerate(ops, 1):
                print(f"{i}. {o.nombre} ({o.plataforma}) - {'✓' if o.verificada else '✗'} - Honduras: {'Sí' if o.disponible_honduras else 'No'}")

        elif opcion == "2":
            ops = gestor.listar(solo_honduras=True)
            for i, o in enumerate(ops, 1):
                print(f"{i}. {o.nombre} ({o.plataforma}) - Ingreso: {o.ingreso_estimado}")

        elif opcion == "3":
            ops = gestor.listar(solo_verificadas=True)
            for i, o in enumerate(ops, 1):
                print(f"{i}. {o.nombre} ({o.plataforma}) - {o.metodo_pago}")

        elif opcion == "4":
            termino = input("Término de búsqueda: ").strip()
            ops = gestor.buscar(termino)
            if ops:
                for i, o in enumerate(ops, 1):
                    gestor.mostrar(o)
            else:
                print("No se encontraron resultados.")

        elif opcion == "5":
            print("\n--- Nueva Oportunidad ---")
            nombre = input("Nombre: ").strip()
            plataforma = input("Plataforma: ").strip()
            descripcion = input("Descripción: ").strip()
            requisitos = [r.strip() for r in input("Requisitos (separados por ;): ").split(";") if r.strip()]
            metodo_pago = input("Método de pago: ").strip()
            moneda = input("Moneda: ").strip()
            ingreso = input("Ingreso estimado: ").strip()
            honduras = input("Disponible en Honduras (s/n): ").strip().lower() == "s"
            inversion = float(input("Inversión inicial (0 si ninguna): ").strip() or "0")
            habilidades = [h.strip() for h in input("Habilidades (separadas por ;): ").split(";") if h.strip()]
            url = input("URL: ").strip()
            verificada = input("Verificada (s/n): ").strip().lower() == "s"
            fuente = input("Fuente: ").strip()

            op = OportunidadIngreso(
                nombre=nombre,
                plataforma=plataforma,
                descripcion=descripcion,
                requisitos=requisitos,
                metodo_pago=metodo_pago,
                moneda=moneda,
                ingreso_estimado=ingreso,
                disponible_honduras=honduras,
                inversion_inicial=inversion,
                habilidades_requeridas=habilidades,
                url=url,
                verificada=verificada,
                fuente=fuente
            )
            if gestor.agregar(op):
                print("✓ Oportunidad agregada correctamente")
            else:
                print("✗ No se pudo agregar (duplicado)")

        elif opcion == "6":
            total = len(gestor.oportunidades)
            honduras = len([o for o in gestor.oportunidades if o.disponible_honduras])
            verificadas = len([o for o in gestor.oportunidades if o.verificada])
            sin_inversion = len([o for o in gestor.oportunidades if o.inversion_inicial == 0])
            print(f"\nTotal oportunidades: {total}")
            print(f"Disponibles en Honduras: {honduras}")
            print(f"Verificadas: {verificadas}")
            print(f"Sin inversión inicial: {sin_inversion}")

        elif opcion == "7":
            gestor.cargar()
            print("✓ Recargado desde archivo")

        elif opcion == "0":
            print("¡Hasta luego!")
            break

        else:
            print("Opción inválida")


def modo_no_interactivo(gestor: GestorOportunidades) -> None:
    """Ejecuta en modo no interactivo para pruebas."""
    print("=== MODO PRUEBA AUTOMÁTICA ===\n")

    # Agregar oportunidades iniciales
    iniciales = crear_oportunidades_iniciales()
    for op in iniciales:
        if gestor.agregar(op):
            print(f"✓ Agregada: {op.nombre}")
        else:
            print(f"- Ya existe: {op.nombre}")

    print(f"\nTotal en base de datos: {len(gestor.oportunidades)}")

    # Listar oportunidades para Honduras
    print("\n--- Oportunidades para Honduras ---")
    for o in gestor.listar(solo_honduras=True):
        print(f"• {o.nombre} ({o.plataforma}) - {o.ingreso_estimado} - {o.metodo_pago}")

    # Listar verificadas
    print("\n--- Oportunidades Verificadas ---")
    for o in gestor.listar(solo_verificadas=True):
        print(f"• {o.nombre} ({o.plataforma}) - {o.fuente}")

    # Búsqueda
    print("\n--- Búsqueda 'Python' ---")
    for o in gestor.buscar("Python"):
        print(f"• {o.nombre} - Habilidades: {', '.join(o.habilidades_requeridas)}")

    # Estadísticas
    print("\n--- Estadísticas ---")
    total = len(gestor.oportunidades)
    honduras = len([o for o in gestor.oportunidades if o.disponible_honduras])
    verificadas = len([o for o in gestor.oportunidades if o.verificada])
    sin_inv = len([o for o in gestor.oportunidades if o.inversion_inicial == 0])
    print(f"Total: {total} | Honduras: {honduras} | Verificadas: {verificadas} | Sin inversión: {sin_inv}")


def main():
    gestor = GestorOportunidades()

    if len(sys.argv) > 1 and sys.argv[1] == "--auto":
        modo_no_interactivo(gestor)
    else:
        # Si el archivo está vacío, poblar con datos iniciales
        if not gestor.oportunidades:
            print("Base de datos vacía. Poblando con oportunidades iniciales...")
            for op in crear_oportunidades_iniciales():
                gestor.agregar(op)
            print(f"✓ {len(gestor.oportunidades)} oportunidades cargadas.")

        menu_principal()


if __name__ == "__main__":
    main()