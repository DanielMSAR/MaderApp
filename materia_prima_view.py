from nicegui import ui, app
from db import conectar_db


def configurar_estilos_materia_prima():
    ui.colors(
        primary='#0284c7',
        secondary='#0369a1',
        accent='#38bdf8',
        positive='#0ea5e9',
        negative='#ef4444',
        dark='#0f172a',
    )


def obtener_materias_primas(idempresa):
    conexion = conectar_db()
    if not conexion:
        return []
    try:
        with conexion.cursor() as cursor:
            sql = """
                SELECT id, codigo, detalle, COALESCE(activo, 1) AS activo
                FROM materia_prima
                WHERE idempresa = %s
                ORDER BY detalle ASC, id DESC
            """
            cursor.execute(sql, (idempresa,))
            filas = cursor.fetchall()
            for fila in filas:
                fila['codigo_display'] = (fila.get('codigo') or '').strip() or '-'
            return filas
    except Exception as e:
        print(f"Error al obtener materias primas: {e}")
        return []
    finally:
        conexion.close()


def existe_codigo_materia_prima(idempresa, codigo, excluir_id=None):
    if not codigo:
        return False
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            if excluir_id is not None:
                cursor.execute(
                    "SELECT id FROM materia_prima WHERE idempresa = %s AND codigo = %s AND id <> %s",
                    (idempresa, codigo, excluir_id),
                )
            else:
                cursor.execute(
                    "SELECT id FROM materia_prima WHERE idempresa = %s AND codigo = %s",
                    (idempresa, codigo),
                )
            return cursor.fetchone() is not None
    except Exception as e:
        print(f"Error al validar código de materia prima: {e}")
        return False
    finally:
        conexion.close()


def insertar_materia_prima(idempresa, codigo, detalle, activo=1, id_usuario=None):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = """
                INSERT INTO materia_prima (idempresa, codigo, detalle, activo, USUALTA, FALTA)
                VALUES (%s, %s, %s, %s, %s, NOW())
            """
            cursor.execute(sql, (idempresa, codigo, detalle, activo, id_usuario))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al insertar materia prima: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


def actualizar_materia_prima(idempresa, id_mp, codigo, detalle, activo=1, id_usuario=None):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = """
                UPDATE materia_prima
                SET codigo=%s, detalle=%s, activo=%s, USUMODI=%s, FMODI=NOW()
                WHERE id=%s AND idempresa=%s
            """
            cursor.execute(sql, (codigo, detalle, activo, id_usuario, id_mp, idempresa))
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar materia prima: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


def eliminar_materia_prima(idempresa, id_mp):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "DELETE FROM materia_prima WHERE id=%s AND idempresa=%s",
                (id_mp, idempresa),
            )
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar materia prima: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


@ui.page('/materia-prima')
def pagina_materia_prima():
    configurar_estilos_materia_prima()

    if not app.storage.user.get('autenticado', False) or not app.storage.user.get('idempresa'):
        ui.navigate.to('/login')
        return

    usuario_actual = app.storage.user.get('usuario', 'Invitado')
    nivel_actual = app.storage.user.get('nivel', 0)
    id_usuario_actual = app.storage.user.get('id_usuario')
    idempresa_actual = app.storage.user['idempresa']
    empresa_actual = app.storage.user.get('empresa_nombre', 'Sin empresa')

    def cerrar_sesion():
        app.storage.user.clear()
        ui.navigate.to('/login')

    # Header corporativo
    with ui.header().classes('bg-primary text-white items-center justify-between px-6 py-3 shadow-md'):
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat dense color=white').classes('text-white mr-2')
            ui.image('/assets/logo.png').classes('w-8 h-8 object-contain bg-white rounded p-0.5')
            ui.label(f"Materia Prima | {empresa_actual}").classes('text-lg font-bold tracking-wide')

        with ui.row().classes('items-center gap-4'):
            ui.label(f"Usuario: {usuario_actual} (Nivel {nivel_actual})").classes('text-sm font-medium')
            ui.button('Cerrar Sesión', on_click=cerrar_sesion).props('flat dense').classes('text-white hover:bg-sky-600')

    with ui.column().classes('w-full p-6 bg-slate-100 min-h-screen gap-4'):
        with ui.row().classes('w-full items-center justify-between flex-wrap gap-4'):
            ui.label('Gestión de Materia Prima').classes('text-2xl font-bold text-slate-800')
            with ui.row().classes('items-center gap-3'):
                buscar_input = ui.input(placeholder='Buscar por código o detalle...').props('outlined dense clearable bg-color=white').classes('w-64')
                with buscar_input.add_slot('prepend'):
                    ui.icon('search').classes('text-slate-400')
                ui.button('Nueva Materia Prima', icon='add', on_click=lambda: abrir_modal_mp()).classes('bg-positive text-white')

        columns = [
            {'name': 'id', 'label': 'ID', 'field': 'id', 'required': True, 'sortable': True, 'align': 'left'},
            {'name': 'codigo_display', 'label': 'Código', 'field': 'codigo_display', 'sortable': True, 'align': 'left'},
            {'name': 'detalle', 'label': 'Detalle', 'field': 'detalle', 'sortable': True, 'align': 'left'},
            {'name': 'activo', 'label': 'Estado', 'field': 'activo', 'sortable': True, 'align': 'center'},
            {'name': 'acciones', 'label': 'Acciones', 'field': 'acciones', 'align': 'center'},
        ]

        table = ui.table(
            columns=columns,
            rows=[],
            row_key='id',
            pagination=15,
        ).classes('w-full bg-white shadow-sm rounded')
        table.bind_filter_from(buscar_input, 'value')

        table.add_slot('body-cell-activo', '''
            <q-td :props="props">
                <q-badge :color="props.value == 1 ? 'positive' : 'grey-6'">
                    {{ props.value == 1 ? 'Activo' : 'Inactivo' }}
                </q-badge>
            </q-td>
        ''')

        table.add_slot('body-cell-acciones', '''
            <q-td :props="props">
                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('editar', props.row)" />
                <q-btn flat round dense color="negative" icon="delete" @click="() => $parent.$emit('eliminar', props.row)" />
            </q-td>
        ''')

        def cargar_datos():
            table.rows = obtener_materias_primas(idempresa_actual)
            table.update()

        estado_modal = {'id': None}

        with ui.dialog() as modal_mp:
            with ui.card().classes('w-full max-w-md p-6'):
                titulo_modal = ui.label('Nueva Materia Prima').classes('text-xl font-bold text-slate-700 mb-4')

                codigo_input = ui.input('Código').classes('w-full mb-3').props('outlined dense maxlength=20')
                detalle_input = ui.input('Detalle *').classes('w-full mb-3').props('outlined dense maxlength=100')
                activo_switch = ui.switch('Activo', value=True)

                with ui.row().classes('w-full justify-end mt-6 gap-2'):
                    ui.button('Cancelar', on_click=modal_mp.close).props('flat text-color=slate-500')

                    def guardar():
                        codigo_raw = (codigo_input.value or '').strip()
                        codigo = codigo_raw if codigo_raw else None
                        detalle = (detalle_input.value or '').strip()
                        activo = 1 if activo_switch.value else 0

                        if not detalle:
                            ui.notify('El campo Detalle es obligatorio', type='warning')
                            return

                        if codigo and existe_codigo_materia_prima(idempresa_actual, codigo, excluir_id=estado_modal['id']):
                            ui.notify(f"Ya existe una materia prima con el código '{codigo}'", type='warning')
                            return

                        if estado_modal['id']:
                            ok = actualizar_materia_prima(
                                idempresa_actual,
                                estado_modal['id'],
                                codigo,
                                detalle,
                                activo,
                                id_usuario_actual,
                            )
                            if ok:
                                ui.notify('Materia prima actualizada correctamente', type='positive')
                                modal_mp.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al actualizar materia prima', type='negative')
                        else:
                            ok = insertar_materia_prima(
                                idempresa_actual,
                                codigo,
                                detalle,
                                activo,
                                id_usuario_actual,
                            )
                            if ok:
                                ui.notify('Materia prima creada correctamente', type='positive')
                                modal_mp.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al crear materia prima', type='negative')

                    ui.button('Guardar', on_click=guardar).classes('bg-primary text-white px-4')

        def abrir_modal_mp(mp=None):
            if mp:
                titulo_modal.text = 'Editar Materia Prima'
                estado_modal['id'] = mp['id']
                codigo_input.value = mp.get('codigo') or ''
                detalle_input.value = mp.get('detalle') or ''
                activo_switch.value = bool(mp.get('activo', 1))
            else:
                titulo_modal.text = 'Nueva Materia Prima'
                estado_modal['id'] = None
                codigo_input.value = ''
                detalle_input.value = ''
                activo_switch.value = True
            modal_mp.open()

        def confirmar_eliminar(mp):
            with ui.dialog() as modal_eliminar:
                with ui.card().classes('p-6'):
                    ui.label('Confirmar Eliminación').classes('text-lg font-bold text-slate-700 mb-2')
                    ui.label(f"¿Estás seguro de que deseas eliminar '{mp['detalle']}'?").classes('text-slate-600')
                    with ui.row().classes('w-full justify-end mt-4 gap-2'):
                        ui.button('Cancelar', on_click=modal_eliminar.close).props('flat')

                        def proceder():
                            if eliminar_materia_prima(idempresa_actual, mp['id']):
                                ui.notify('Materia prima eliminada exitosamente', type='positive')
                                cargar_datos()
                            else:
                                ui.notify('Error al eliminar materia prima', type='negative')
                            modal_eliminar.close()

                        ui.button('Eliminar', on_click=proceder).classes('bg-negative text-white')
            modal_eliminar.open()

        table.on('editar', lambda e: abrir_modal_mp(e.args))
        table.on('eliminar', lambda e: confirmar_eliminar(e.args))

        cargar_datos()
