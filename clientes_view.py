from nicegui import ui, app
from db import conectar_db

# Helper to fetch all clients scoped by company
def obtener_clientes(idempresa):
    conexion = conectar_db()
    if not conexion:
        return []
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT idcliente, razonsocial, cuit, direccion, idlocalidad, telefono, email "
                "FROM clientes WHERE idempresa = %s",
                (idempresa,),
            )
            return cursor.fetchall()
    except Exception as e:
        print(f"Error al obtener clientes: {e}")
        return []
    finally:
        if conexion:
            conexion.close()

def insertar_cliente(idempresa, razonsocial, cuit, direccion, idlocalidad, telefono, email):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = (
                "INSERT INTO clientes (idempresa, razonsocial, cuit, direccion, idlocalidad, telefono, email) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)"
            )
            cursor.execute(sql, (idempresa, razonsocial, cuit, direccion, idlocalidad, telefono, email))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al insertar cliente: {e}")
        return False
    finally:
        if conexion:
            conexion.close()

def actualizar_cliente(idempresa, idcliente, razonsocial, cuit, direccion, idlocalidad, telefono, email):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = (
                "UPDATE clientes "
                "SET razonsocial=%s, cuit=%s, direccion=%s, idlocalidad=%s, telefono=%s, email=%s "
                "WHERE idcliente=%s AND idempresa=%s"
            )
            cursor.execute(sql, (razonsocial, cuit, direccion, idlocalidad, telefono, email, idcliente, idempresa))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar cliente: {e}")
        return False
    finally:
        if conexion:
            conexion.close()

def eliminar_cliente(idempresa, idcliente):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            cursor.execute("DELETE FROM clientes WHERE idcliente=%s AND idempresa=%s", (idcliente, idempresa))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar cliente: {e}")
        return False
    finally:
        if conexion:
            conexion.close()

@ui.page('/clientes')
def pagina_clientes():
    if not app.storage.user.get('autenticado', False) or not app.storage.user.get('idempresa'):
        ui.navigate.to('/login')
        return

    usuario_actual = app.storage.user.get('usuario', 'Invitado')
    nivel_actual = app.storage.user.get('nivel', 0)
    idempresa_actual = app.storage.user['idempresa']
    empresa_actual = app.storage.user.get('empresa_nombre', 'Sin empresa')
    
    def cerrar_sesion():
        app.storage.user.clear()
        ui.navigate.to('/login')

    # Header corporativo (similar al dashboard, pero con botón de retroceso)
    with ui.header().classes('bg-primary text-white items-center justify-between px-6 py-3 shadow-md'):
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat dense color=white').classes('text-white mr-2')
            ui.image('/assets/logo.png').classes('w-8 h-8 object-contain bg-white rounded p-0.5')
            ui.label(f"Clientes | {empresa_actual}").classes('text-lg font-bold tracking-wide')
        
        with ui.row().classes('items-center gap-4'):
            ui.label(f"Usuario: {usuario_actual} (Nivel {nivel_actual})").classes('text-sm font-medium')
            ui.button('Cerrar Sesión', on_click=cerrar_sesion).props('flat dense').classes('text-white hover:bg-sky-600')

    with ui.column().classes('w-full p-6 bg-slate-100 min-h-screen gap-4'):
        with ui.row().classes('w-full items-center justify-between'):
            ui.label('Gestión de Clientes').classes('text-2xl font-bold text-slate-800')
            ui.button('Nuevo Cliente', icon='add', on_click=lambda: abrir_modal_cliente()).classes('bg-positive text-white')

        # Grid configuration
        columns = [
            {'name': 'idcliente', 'label': 'ID', 'field': 'idcliente', 'required': True, 'align': 'left'},
            {'name': 'razonsocial', 'label': 'Razón Social', 'field': 'razonsocial', 'sortable': True, 'align': 'left'},
            {'name': 'cuit', 'label': 'CUIT', 'field': 'cuit', 'sortable': True, 'align': 'left'},
            {'name': 'telefono', 'label': 'Teléfono', 'field': 'telefono', 'align': 'left'},
            {'name': 'email', 'label': 'Email', 'field': 'email', 'align': 'left'},
            {'name': 'acciones', 'label': 'Acciones', 'field': 'acciones', 'align': 'center'}
        ]

        table = ui.table(columns=columns, rows=[], row_key='idcliente').classes('w-full bg-white shadow-sm rounded')
        
        # Agregamos los slots de la tabla para las acciones
        table.add_slot('body-cell-acciones', '''
            <q-td :props="props">
                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('editar', props.row)" />
                <q-btn flat round dense color="negative" icon="delete" @click="() => $parent.$emit('eliminar', props.row)" />
            </q-td>
        ''')

        def cargar_datos():
            clientes = obtener_clientes(idempresa_actual)
            table.rows = clientes
            table.update()

        # Modal
        with ui.dialog() as modal_cliente:
            with ui.card().classes('w-full max-w-lg p-6'):
                titulo_modal = ui.label('Nuevo Cliente').classes('text-xl font-bold text-slate-700 mb-4')
                
                # Campos (Inputs)
                id_input = ui.number().style('display: none;') # Oculto, usado para el update
                with ui.row().classes('w-full gap-4'):
                    razonsocial_input = ui.input('Razón Social').classes('flex-1')
                    cuit_input = ui.input('CUIT').classes('flex-1')
                with ui.row().classes('w-full gap-4'):
                    direccion_input = ui.input('Dirección').classes('flex-1')
                    idlocalidad_input = ui.number('ID Localidad').classes('w-32').props('clearable') # O podríamos hacer un select
                with ui.row().classes('w-full gap-4'):
                    telefono_input = ui.input('Teléfono').classes('flex-1')
                    email_input = ui.input('Email').classes('flex-1')
                
                with ui.row().classes('w-full justify-end mt-6 gap-2'):
                    ui.button('Cancelar', on_click=modal_cliente.close).props('flat text-color=slate-500')
                    def guardar():
                        if id_input.value:
                            # Update
                            if actualizar_cliente(idempresa_actual, id_input.value, razonsocial_input.value, cuit_input.value, direccion_input.value, idlocalidad_input.value, telefono_input.value, email_input.value):
                                ui.notify('Cliente actualizado correctamente', type='positive')
                                modal_cliente.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al actualizar', type='negative')
                        else:
                            # Insert
                            if insertar_cliente(idempresa_actual, razonsocial_input.value, cuit_input.value, direccion_input.value, idlocalidad_input.value, telefono_input.value, email_input.value):
                                ui.notify('Cliente creado correctamente', type='positive')
                                modal_cliente.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al guardar', type='negative')

                    ui.button('Guardar', on_click=guardar).classes('bg-primary text-white px-4')

        def abrir_modal_cliente(cliente=None):
            if cliente:
                titulo_modal.text = 'Editar Cliente'
                id_input.value = cliente['idcliente']
                razonsocial_input.value = cliente['razonsocial']
                cuit_input.value = cliente['cuit']
                direccion_input.value = cliente['direccion']
                idlocalidad_input.value = cliente['idlocalidad']
                telefono_input.value = cliente['telefono']
                email_input.value = cliente['email']
            else:
                titulo_modal.text = 'Nuevo Cliente'
                id_input.value = None
                razonsocial_input.value = ''
                cuit_input.value = ''
                direccion_input.value = ''
                idlocalidad_input.value = None
                telefono_input.value = ''
                email_input.value = ''
            modal_cliente.open()

        def confirmar_eliminar(cliente):
            with ui.dialog() as modal_eliminar:
                with ui.card().classes('p-6'):
                    ui.label('Confirmar Eliminación').classes('text-lg font-bold text-slate-700 mb-2')
                    ui.label(f"¿Estás seguro de que deseas eliminar al cliente '{cliente['razonsocial']}'?").classes('text-slate-600')
                    with ui.row().classes('w-full justify-end mt-4 gap-2'):
                        ui.button('Cancelar', on_click=modal_eliminar.close).props('flat')
                        def proceder():
                            if eliminar_cliente(idempresa_actual, cliente['idcliente']):
                                ui.notify('Cliente eliminado exitosamente', type='positive')
                                cargar_datos()
                            else:
                                ui.notify('Error al eliminar', type='negative')
                            modal_eliminar.close()
                        ui.button('Eliminar', on_click=proceder).classes('bg-negative text-white')
            modal_eliminar.open()

        table.on('editar', lambda e: abrir_modal_cliente(e.args))
        table.on('eliminar', lambda e: confirmar_eliminar(e.args))

        # Carga inicial
        cargar_datos()
