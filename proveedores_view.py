from nicegui import ui, app
from db import conectar_db


def configurar_estilos_proveedores():
    ui.colors(
        primary='#0284c7',
        secondary='#0369a1',
        accent='#38bdf8',
        positive='#0ea5e9',
        negative='#ef4444',
        dark='#0f172a',
    )


def obtener_catalogos_proveedores(idempresa):
    """Carga combos de categorías (por empresa), IVA y localidades (globales)."""
    catalogos = {'categorias': {}, 'ivas': {}, 'localidades': {}}
    conexion = conectar_db()
    if not conexion:
        return catalogos

    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT ID, categoria FROM cat_prov WHERE idempresa = %s ORDER BY categoria ASC",
                (idempresa,),
            )
            catalogos['categorias'] = {
                row['ID']: row['categoria']
                for row in cursor.fetchall()
                if row.get('categoria')
            }

            cursor.execute("SELECT idiva, iva FROM iva ORDER BY idiva ASC")
            catalogos['ivas'] = {
                row['idiva']: row['iva']
                for row in cursor.fetchall()
                if row.get('iva') is not None
            }

            cursor.execute(
                "SELECT idlocalidad, localidad, cp FROM localidades ORDER BY localidad ASC"
            )
            for row in cursor.fetchall():
                nombre = (row.get('localidad') or '').strip()
                cp = (row.get('cp') or '').strip()
                if nombre:
                    catalogos['localidades'][row['idlocalidad']] = (
                        f"{nombre} ({cp})" if cp else nombre
                    )
        return catalogos
    except Exception as e:
        print(f"Error al obtener catálogos de proveedores: {e}")
        return catalogos
    finally:
        conexion.close()


def obtener_proveedores(idempresa):
    conexion = conectar_db()
    if not conexion:
        return []
    try:
        with conexion.cursor() as cursor:
            sql = """
                SELECT p.id, p.razonsocial, p.apellido, p.nombres, p.cuit, p.DNI,
                       p.idiva, i.iva AS iva_nombre,
                       p.idcategoria, c.categoria AS categoria_nombre,
                       p.direccion, p.idlocalidad, l.localidad AS localidad_nombre,
                       p.telefono, p.celular, p.email,
                       p.cbu, p.ctabanco, p.Obs, COALESCE(p.activo, 1) AS activo
                FROM proveedores p
                LEFT JOIN cat_prov c ON c.ID = p.idcategoria AND c.idempresa = p.idempresa
                LEFT JOIN iva i ON i.idiva = p.idiva
                LEFT JOIN localidades l ON l.idlocalidad = p.idlocalidad
                WHERE p.idempresa = %s
                ORDER BY COALESCE(NULLIF(p.razonsocial, ''), CONCAT_WS(' ', p.apellido, p.nombres)) ASC, p.id DESC
            """
            cursor.execute(sql, (idempresa,))
            filas = cursor.fetchall()
            for fila in filas:
                apellido = (fila.get('apellido') or '').strip()
                nombres = (fila.get('nombres') or '').strip()
                fila['nombre_completo'] = ' '.join(p for p in (apellido, nombres) if p)
                fila['telefono_display'] = (
                    (fila.get('celular') or '').strip()
                    or (fila.get('telefono') or '').strip()
                    or '-'
                )
                fila['categoria_nombre'] = fila.get('categoria_nombre') or '-'
            return filas
    except Exception as e:
        print(f"Error al obtener proveedores: {e}")
        return []
    finally:
        conexion.close()


def insertar_proveedor(idempresa, datos, id_usuario=None):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = """
                INSERT INTO proveedores (
                    idempresa, razonsocial, apellido, nombres, cuit, DNI,
                    idiva, idcategoria, direccion, idlocalidad,
                    telefono, celular, email, cbu, ctabanco, Obs, activo,
                    USUALTA, FALTA, fechaalta
                ) VALUES (
                    %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, NOW(), NOW()
                )
            """
            params = (
                idempresa,
                datos['razonsocial'],
                datos['apellido'],
                datos['nombres'],
                datos['cuit'],
                datos['DNI'],
                datos['idiva'],
                datos['idcategoria'],
                datos['direccion'],
                datos['idlocalidad'],
                datos['telefono'],
                datos['celular'],
                datos['email'],
                datos['cbu'],
                datos['ctabanco'],
                datos['Obs'],
                datos['activo'],
                id_usuario,
            )
            cursor.execute(sql, params)
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al insertar proveedor: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


def actualizar_proveedor(idempresa, id_proveedor, datos, id_usuario=None):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = """
                UPDATE proveedores
                SET razonsocial=%s, apellido=%s, nombres=%s, cuit=%s, DNI=%s,
                    idiva=%s, idcategoria=%s, direccion=%s, idlocalidad=%s,
                    telefono=%s, celular=%s, email=%s, cbu=%s, ctabanco=%s,
                    Obs=%s, activo=%s, USUMODI=%s, FMODI=NOW()
                WHERE id=%s AND idempresa=%s
            """
            params = (
                datos['razonsocial'],
                datos['apellido'],
                datos['nombres'],
                datos['cuit'],
                datos['DNI'],
                datos['idiva'],
                datos['idcategoria'],
                datos['direccion'],
                datos['idlocalidad'],
                datos['telefono'],
                datos['celular'],
                datos['email'],
                datos['cbu'],
                datos['ctabanco'],
                datos['Obs'],
                datos['activo'],
                id_usuario,
                id_proveedor,
                idempresa,
            )
            cursor.execute(sql, params)
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar proveedor: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


def eliminar_proveedor(idempresa, id_proveedor):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "DELETE FROM proveedores WHERE id=%s AND idempresa=%s",
                (id_proveedor, idempresa),
            )
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar proveedor: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


@ui.page('/proveedores')
def pagina_proveedores():
    configurar_estilos_proveedores()

    if not app.storage.user.get('autenticado', False) or not app.storage.user.get('idempresa'):
        ui.navigate.to('/login')
        return

    usuario_actual = app.storage.user.get('usuario', 'Invitado')
    nivel_actual = app.storage.user.get('nivel', 0)
    id_usuario_actual = app.storage.user.get('id_usuario')
    idempresa_actual = app.storage.user['idempresa']
    empresa_actual = app.storage.user.get('empresa_nombre', 'Sin empresa')

    catalogos = obtener_catalogos_proveedores(idempresa_actual)

    def cerrar_sesion():
        app.storage.user.clear()
        ui.navigate.to('/login')

    # Header corporativo
    with ui.header().classes('bg-primary text-white items-center justify-between px-6 py-3 shadow-md'):
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat dense color=white').classes('text-white mr-2')
            ui.image('/assets/logo.png').classes('w-8 h-8 object-contain bg-white rounded p-0.5')
            ui.label(f"Proveedores | {empresa_actual}").classes('text-lg font-bold tracking-wide')

        with ui.row().classes('items-center gap-4'):
            ui.label(f"Usuario: {usuario_actual} (Nivel {nivel_actual})").classes('text-sm font-medium')
            ui.button('Cerrar Sesión', on_click=cerrar_sesion).props('flat dense').classes('text-white hover:bg-sky-600')

    with ui.column().classes('w-full p-6 bg-slate-100 min-h-screen gap-4'):
        with ui.row().classes('w-full items-center justify-between flex-wrap gap-4'):
            ui.label('Gestión de Proveedores').classes('text-2xl font-bold text-slate-800')
            with ui.row().classes('items-center gap-3'):
                buscar_input = ui.input(placeholder='Buscar proveedor...').props('outlined dense clearable bg-color=white').classes('w-64')
                with buscar_input.add_slot('prepend'):
                    ui.icon('search').classes('text-slate-400')
                ui.button('Nuevo Proveedor', icon='add', on_click=lambda: abrir_modal_proveedor()).classes('bg-positive text-white')

        columns = [
            {'name': 'id', 'label': 'ID', 'field': 'id', 'required': True, 'sortable': True, 'align': 'left'},
            {'name': 'razonsocial', 'label': 'Razón Social', 'field': 'razonsocial', 'sortable': True, 'align': 'left'},
            {'name': 'nombre_completo', 'label': 'Apellido y Nombre', 'field': 'nombre_completo', 'sortable': True, 'align': 'left'},
            {'name': 'cuit', 'label': 'CUIT', 'field': 'cuit', 'sortable': True, 'align': 'left'},
            {'name': 'categoria_nombre', 'label': 'Categoría', 'field': 'categoria_nombre', 'sortable': True, 'align': 'left'},
            {'name': 'telefono_display', 'label': 'Tel. / Cel.', 'field': 'telefono_display', 'align': 'left'},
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
            table.rows = obtener_proveedores(idempresa_actual)
            table.update()

        # Modal de alta / edición
        estado_modal = {'id': None}

        with ui.dialog() as modal_proveedor:
            with ui.card().classes('w-full max-w-2xl p-6'):
                titulo_modal = ui.label('Nuevo Proveedor').classes('text-xl font-bold text-slate-700 mb-4')

                with ui.row().classes('w-full gap-4'):
                    razonsocial_input = ui.input('Razón Social').classes('flex-1').props('outlined dense')
                    cuit_input = ui.input('CUIT').classes('w-48').props('outlined dense')

                with ui.row().classes('w-full gap-4'):
                    apellido_input = ui.input('Apellido').classes('flex-1').props('outlined dense')
                    nombres_input = ui.input('Nombres').classes('flex-1').props('outlined dense')
                    dni_input = ui.input('DNI').classes('w-36').props('outlined dense')

                with ui.row().classes('w-full gap-4'):
                    categoria_select = ui.select(
                        options=catalogos['categorias'],
                        label='Categoría',
                    ).classes('flex-1').props('outlined dense clearable')
                    iva_select = ui.select(
                        options=catalogos['ivas'],
                        label='Condición IVA',
                    ).classes('flex-1').props('outlined dense clearable')

                with ui.row().classes('w-full gap-4'):
                    direccion_input = ui.input('Dirección').classes('flex-1').props('outlined dense')
                    localidad_select = ui.select(
                        options=catalogos['localidades'],
                        label='Localidad',
                        with_input=True,
                    ).classes('flex-1').props('outlined dense clearable')

                with ui.row().classes('w-full gap-4'):
                    telefono_input = ui.input('Teléfono').classes('flex-1').props('outlined dense')
                    celular_input = ui.input('Celular').classes('flex-1').props('outlined dense')
                    email_input = ui.input('Email').classes('flex-1').props('outlined dense')

                with ui.row().classes('w-full gap-4'):
                    cbu_input = ui.input('CBU').classes('flex-1').props('outlined dense')
                    ctabanco_input = ui.input('Cuenta Bancaria').classes('flex-1').props('outlined dense')

                with ui.row().classes('w-full gap-4 items-center'):
                    obs_input = ui.input('Observaciones').classes('flex-1').props('outlined dense')
                    activo_switch = ui.switch('Activo', value=True)

                with ui.row().classes('w-full justify-end mt-6 gap-2'):
                    ui.button('Cancelar', on_click=modal_proveedor.close).props('flat text-color=slate-500')

                    def guardar():
                        razonsocial = (razonsocial_input.value or '').strip()
                        apellido = (apellido_input.value or '').strip()
                        nombres = (nombres_input.value or '').strip()

                        if not razonsocial and not apellido:
                            ui.notify('Ingrese al menos la Razón Social o el Apellido', type='warning')
                            return

                        dni_raw = (dni_input.value or '').strip()
                        dni_val = None
                        if dni_raw:
                            if not dni_raw.isdigit():
                                ui.notify('El DNI debe contener solo números', type='warning')
                                return
                            dni_val = int(dni_raw)

                        datos = {
                            'razonsocial': razonsocial,
                            'apellido': apellido,
                            'nombres': nombres,
                            'cuit': (cuit_input.value or '').strip(),
                            'DNI': dni_val,
                            'idiva': iva_select.value,
                            'idcategoria': categoria_select.value,
                            'direccion': (direccion_input.value or '').strip(),
                            'idlocalidad': localidad_select.value,
                            'telefono': (telefono_input.value or '').strip(),
                            'celular': (celular_input.value or '').strip(),
                            'email': (email_input.value or '').strip(),
                            'cbu': (cbu_input.value or '').strip(),
                            'ctabanco': (ctabanco_input.value or '').strip(),
                            'Obs': (obs_input.value or '').strip(),
                            'activo': 1 if activo_switch.value else 0,
                        }

                        if estado_modal['id']:
                            ok = actualizar_proveedor(idempresa_actual, estado_modal['id'], datos, id_usuario_actual)
                            if ok:
                                ui.notify('Proveedor actualizado correctamente', type='positive')
                                modal_proveedor.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al actualizar proveedor', type='negative')
                        else:
                            ok = insertar_proveedor(idempresa_actual, datos, id_usuario_actual)
                            if ok:
                                ui.notify('Proveedor creado correctamente', type='positive')
                                modal_proveedor.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al crear proveedor', type='negative')

                    ui.button('Guardar', on_click=guardar).classes('bg-primary text-white px-4')

        def abrir_modal_proveedor(proveedor=None):
            if proveedor:
                titulo_modal.text = 'Editar Proveedor'
                estado_modal['id'] = proveedor['id']
                razonsocial_input.value = proveedor.get('razonsocial') or ''
                cuit_input.value = proveedor.get('cuit') or ''
                apellido_input.value = proveedor.get('apellido') or ''
                nombres_input.value = proveedor.get('nombres') or ''
                dni_input.value = str(proveedor['DNI']) if proveedor.get('DNI') not in (None, '', 0) else ''
                categoria_select.value = proveedor.get('idcategoria') if proveedor.get('idcategoria') in catalogos['categorias'] else None
                iva_select.value = proveedor.get('idiva') if proveedor.get('idiva') in catalogos['ivas'] else None
                direccion_input.value = proveedor.get('direccion') or ''
                localidad_select.value = proveedor.get('idlocalidad') if proveedor.get('idlocalidad') in catalogos['localidades'] else None
                telefono_input.value = proveedor.get('telefono') or ''
                celular_input.value = proveedor.get('celular') or ''
                email_input.value = proveedor.get('email') or ''
                cbu_input.value = proveedor.get('cbu') or ''
                ctabanco_input.value = proveedor.get('ctabanco') or ''
                obs_input.value = proveedor.get('Obs') or ''
                activo_switch.value = bool(proveedor.get('activo', 1))
            else:
                titulo_modal.text = 'Nuevo Proveedor'
                estado_modal['id'] = None
                razonsocial_input.value = ''
                cuit_input.value = ''
                apellido_input.value = ''
                nombres_input.value = ''
                dni_input.value = ''
                categoria_select.value = None
                iva_select.value = None
                direccion_input.value = ''
                localidad_select.value = None
                telefono_input.value = ''
                celular_input.value = ''
                email_input.value = ''
                cbu_input.value = ''
                ctabanco_input.value = ''
                obs_input.value = ''
                activo_switch.value = True
            modal_proveedor.open()

        def confirmar_eliminar(proveedor):
            nombre_mostrar = (
                (proveedor.get('razonsocial') or '').strip()
                or proveedor.get('nombre_completo')
                or f"ID {proveedor['id']}"
            )
            with ui.dialog() as modal_eliminar:
                with ui.card().classes('p-6'):
                    ui.label('Confirmar Eliminación').classes('text-lg font-bold text-slate-700 mb-2')
                    ui.label(f"¿Estás seguro de que deseas eliminar al proveedor '{nombre_mostrar}'?").classes('text-slate-600')
                    with ui.row().classes('w-full justify-end mt-4 gap-2'):
                        ui.button('Cancelar', on_click=modal_eliminar.close).props('flat')

                        def proceder():
                            if eliminar_proveedor(idempresa_actual, proveedor['id']):
                                ui.notify('Proveedor eliminado exitosamente', type='positive')
                                cargar_datos()
                            else:
                                ui.notify('Error al eliminar proveedor', type='negative')
                            modal_eliminar.close()

                        ui.button('Eliminar', on_click=proceder).classes('bg-negative text-white')
            modal_eliminar.open()

        table.on('editar', lambda e: abrir_modal_proveedor(e.args))
        table.on('eliminar', lambda e: confirmar_eliminar(e.args))

        cargar_datos()
