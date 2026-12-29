# app.py
from nicegui import ui, app
from db import autenticar_usuario
import clientes_view
import proveedores_view
import materia_prima_view
import productos_view

# Configuración de archivos estáticos (esto sí puede ir a nivel global)
app.add_static_files('/assets', 'assets')

def configurar_estilos():
    # Los estilos se aplican de forma segura dentro del contexto de cada página
    ui.colors(
        primary='#0284c7',
        secondary='#0369a1',
        accent='#38bdf8',
        positive='#0ea5e9',
        negative='#ef4444',
        dark='#0f172a'
    )

@ui.page('/login')
def pagina_login():
    configurar_estilos()
    
    if app.storage.user.get('autenticado', False) and app.storage.user.get('idempresa'):
        ui.navigate.to('/')
        return

    estado_login = {'cuentas': []}

    def completar_login(cuenta):
        app.storage.user['autenticado'] = True
        app.storage.user['id_usuario'] = cuenta['id']
        app.storage.user['usuario'] = cuenta['usuario']
        app.storage.user['nivel'] = cuenta['nivel']
        app.storage.user['idempresa'] = cuenta['idempresa']
        app.storage.user['empresa_nombre'] = cuenta['empresa_nombre']

        ui.notify(f"¡Bienvenido, {cuenta['usuario']} ({cuenta['empresa_nombre']})!", type='positive')
        ui.navigate.to('/')

    with ui.column().classes('w-full h-screen items-center justify-center bg-slate-50'):
        with ui.card().classes('w-96 p-8 shadow-lg rounded-xl bg-white border border-slate-100'):
            ui.label('DG Soluciones').classes('text-xl font-bold text-slate-800 text-center w-full mb-1')
            ui.label('MaderApp - Aserraderos').classes('text-sm text-slate-500 mb-6 text-center w-full')

            with ui.column().classes('w-full gap-0') as paso_credenciales:
                usuario_input = ui.input('Usuario').classes('w-full mb-4').props('outlined dense')
                password_input = ui.input('Contraseña', password=True, password_toggle_button=True).classes('w-full mb-6').props('outlined dense')

                def intentar_login():
                    cuentas = autenticar_usuario(usuario_input.value, password_input.value)

                    if not cuentas:
                        ui.notify('Credenciales inválidas o usuario/empresa inactivos', type='negative')
                        return

                    if len(cuentas) == 1:
                        completar_login(cuentas[0])
                        return

                    # El usuario tiene acceso a más de una empresa: mostramos el selector
                    estado_login['cuentas'] = cuentas
                    opciones = {c['idempresa']: c['empresa_nombre'] for c in cuentas}
                    empresa_select.set_options(opciones, value=cuentas[0]['idempresa'])
                    paso_credenciales.set_visibility(False)
                    paso_empresa.set_visibility(True)

                usuario_input.on('keydown.enter', intentar_login)
                password_input.on('keydown.enter', intentar_login)
                ui.button('INGRESAR', on_click=intentar_login).classes('w-full bg-primary text-white font-semibold py-2 shadow-md')

            with ui.column().classes('w-full gap-0') as paso_empresa:
                ui.label('Seleccione la empresa con la que desea operar:').classes('text-sm text-slate-600 mb-3')
                empresa_select = ui.select(options={}, label='Empresa').classes('w-full mb-6').props('outlined dense')

                def confirmar_empresa():
                    idempresa_elegida = empresa_select.value
                    for cuenta in estado_login['cuentas']:
                        if cuenta['idempresa'] == idempresa_elegida:
                            completar_login(cuenta)
                            return
                    ui.notify('Seleccione una empresa válida', type='negative')

                def volver_a_credenciales():
                    estado_login['cuentas'] = []
                    password_input.value = ''
                    paso_empresa.set_visibility(False)
                    paso_credenciales.set_visibility(True)

                ui.button('CONTINUAR', on_click=confirmar_empresa).classes('w-full bg-primary text-white font-semibold py-2 shadow-md mb-2')
                ui.button('Volver', on_click=volver_a_credenciales).props('flat').classes('w-full text-slate-500')

            paso_empresa.set_visibility(False)

@ui.page('/')
def pagina_dashboard():
    configurar_estilos()
    
    if not app.storage.user.get('autenticado', False) or not app.storage.user.get('idempresa'):
        ui.navigate.to('/login')
        return

    def cerrar_sesion():
        app.storage.user.clear()
        ui.navigate.to('/login')

    usuario_actual = app.storage.user.get('usuario', 'Invitado')
    nivel_actual = app.storage.user.get('nivel', 0)
    empresa_actual = app.storage.user.get('empresa_nombre', 'Sin empresa')

    # Header corporativo posicionado correctamente como elemento de nivel superior
    with ui.header().classes('bg-primary text-white items-center justify-between px-6 py-3 shadow-md'):
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='menu', on_click=lambda: drawer.toggle()).props('flat dense color=white').classes('text-white')
            ui.image('/assets/logo.png').classes('w-8 h-8 object-contain bg-white rounded p-0.5')
            ui.label(f"MaderApp | {empresa_actual}").classes('text-lg font-bold tracking-wide')
        
        with ui.row().classes('items-center gap-4'):
            ui.label(f"Usuario: {usuario_actual} (Nivel {nivel_actual})").classes('text-sm font-medium')
            ui.button('Cerrar Sesión', on_click=cerrar_sesion).props('flat dense').classes('text-white hover:bg-sky-600')

    # Menú Lateral (Sidebar)
    with ui.left_drawer(value=True).classes('bg-white border-r border-slate-200 shadow-sm') as drawer:
        ui.label('MENU').classes('text-xs font-bold text-slate-400 px-4 pt-4 pb-2 tracking-wider')
        
        with ui.expansion('ABM', icon='folder').classes('w-full text-slate-700 font-medium').props('default-opened'):
            ui.button('Clientes', on_click=lambda: ui.navigate.to('/clientes')).props('flat align=left').classes('w-full text-slate-600 hover:bg-slate-50 pl-14')
            ui.button('Proveedores', on_click=lambda: ui.navigate.to('/proveedores')).props('flat align=left').classes('w-full text-slate-600 hover:bg-slate-50 pl-14')
            ui.button('Productos', on_click=lambda: ui.navigate.to('/productos')).props('flat align=left').classes('w-full text-slate-600 hover:bg-slate-50 pl-14')
            ui.button('Materia Prima', on_click=lambda: ui.navigate.to('/materia-prima')).props('flat align=left').classes('w-full text-slate-600 hover:bg-slate-50 pl-14')

        with ui.expansion('MOVIMIENTOS', icon='swap_horiz').classes('w-full text-slate-700 font-medium'):
            ui.button('Ingreso Materia prima', on_click=lambda: ui.notify('Ir a Ingreso Materia prima')).props('flat align=left').classes('w-full text-slate-600 hover:bg-slate-50 pl-14')
            ui.button('Ingreso productos', on_click=lambda: ui.notify('Ir a Ingreso productos')).props('flat align=left').classes('w-full text-slate-600 hover:bg-slate-50 pl-14')

    # Contenedor Principal del Dashboard
    with ui.column().classes('w-full p-6 bg-slate-100 min-h-screen gap-6'):
        ui.label('Panel de Control - Producción y Stock').classes('text-2xl font-bold text-slate-800')

        # Tarjetas de métricas
        with ui.row().classes('w-full gap-4 flex-wrap'):
            with ui.card().classes('p-4 rounded-xl shadow border-l-4 border-green-500'):
                ui.label('INGRESOS COBRADOS').classes('text-xs font-semibold text-gray-500 uppercase tracking-wider')
                ui.label('$ 10.000.000').classes('text-3xl font-bold text-gray-800 my-1')
    
                # Línea con letra más pequeña para la comparativa del mes anterior
                with ui.row().classes('items-center gap-1'):
                    ui.label('Mes anterior').classes('text-xs text-gray-400')
                    ui.label('+25%').classes('text-xs font-bold text-green-600')
                    ui.label('+$2.000.000').classes('text-xs text-gray-500')
            
            with ui.card().classes('flex-1 min-w-[200px] p-4 bg-white border-l-4 border-red-400 shadow-sm'):
                ui.label('EGRESOS PAGADOS').classes('text-xs font-bold text-slate-400 uppercase')
                ui.label('$5.000.000').classes('text-3xl font-bold text-slate-700 mt-1')
                
                # Texto pequeño para egresos (ej: aumentó un 10%)
                with ui.row().classes('items-center gap-1 mt-2'):
                    ui.label('Mes anterior').classes('text-xs text-gray-400')
                    ui.label('+10%').classes('text-xs font-bold text-red-500')
                    ui.label('+$500.000').classes('text-xs text-gray-500')

            with ui.card().classes('flex-1 min-w-[200px] p-4 bg-white border-l-4 border-secondary shadow-sm'):
                ui.label('FLUJO NETO DEL MES').classes('text-xs font-bold text-slate-400 uppercase')
                ui.label('$ 5.000.000').classes('text-3xl font-bold text-slate-700 mt-1')
                
                # Texto pequeño para flujo neto
                with ui.row().classes('items-center gap-1 mt-2'):
                    ui.label('Mes anterior').classes('text-xs text-gray-400')
                    ui.label('+25%').classes('text-xs font-bold text-green-600')
                    ui.label('+$1.000.000').classes('text-xs text-gray-500')

            with ui.card().classes('flex-1 min-w-[200px] p-4 bg-white border-l-4 border-slate-400 shadow-sm'):
                ui.label('SALDO ACTUAL EN CAJA + BANCOS').classes('text-xs font-bold text-slate-400 uppercase')
                ui.label('$ 12,890').classes('text-3xl font-bold text-slate-700 mt-1')
                # Texto pequeño para flujo neto
                with ui.row().classes('items-center gap-1 mt-2'):
                    ui.label('Mes anterior').classes('text-xs text-gray-400')
                    ui.label('+25%').classes('text-xs font-bold text-green-600')
                    ui.label('+$1.000.000').classes('text-xs text-gray-500')

        # Accesos Rápidos
        with ui.card().classes('w-full p-6 bg-white shadow-sm rounded-xl'):
            ui.label('Accesos Rápidos').classes('text-lg font-semibold text-slate-700 mb-4')
            with ui.row().classes('gap-4'):
                ui.button('Recepción de Materia Prima', icon='add_box').classes('bg-primary text-white')
                ui.button('Control de Producción', icon='precision_manufacturing').classes('bg-secondary text-white')
                ui.button('Generar Remito', icon='receipt_long').classes('bg-sky-500 text-white')

ui.run(port=9090, title='MaderApp - DG Soluciones', favicon='🌲', storage_secret='maderapp_secret_key_2026', reload=False)