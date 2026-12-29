from nicegui import ui, app
from db import conectar_db


def configurar_estilos_productos():
    ui.colors(
        primary='#0284c7',
        secondary='#0369a1',
        accent='#38bdf8',
        positive='#0ea5e9',
        negative='#ef4444',
        dark='#0f172a',
    )


def _a_float(valor, default=0.0):
    if valor in (None, ''):
        return default
    try:
        return float(valor)
    except (TypeError, ValueError):
        return default


def _a_int(valor, default=0):
    if valor in (None, ''):
        return default
    try:
        return int(float(valor))
    except (TypeError, ValueError):
        return default


def _formatear_numero(valor):
    num = _a_float(valor, 0.0)
    return f"{num:g}"


def _formatear_moneda(valor):
    num = _a_float(valor, 0.0)
    return f"$ {num:,.2f}"


def obtener_catalogos_productos(idempresa):
    """Carga combos de categorías, unidades, proveedores y tipos filtrados por empresa."""
    catalogos = {'categorias': {}, 'unidades': {}, 'proveedores': {}, 'tipos': {}}
    conexion = conectar_db()
    if not conexion:
        return catalogos

    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                SELECT id_categoria, categoria
                FROM categorias
                WHERE idempresa = %s AND COALESCE(activo, 1) = 1
                ORDER BY categoria ASC
                """,
                (idempresa,),
            )
            catalogos['categorias'] = {
                row['id_categoria']: (row['categoria'] or '').strip()
                for row in cursor.fetchall()
                if (row.get('categoria') or '').strip()
            }

            cursor.execute(
                """
                SELECT IDunidad, UNIDAD, abreviatura
                FROM unidades
                WHERE idempresa = %s AND COALESCE(activo, 1) = 1
                ORDER BY UNIDAD ASC
                """,
                (idempresa,),
            )
            for row in cursor.fetchall():
                nombre = (row.get('UNIDAD') or '').strip()
                abrev = (row.get('abreviatura') or '').strip()
                if nombre:
                    catalogos['unidades'][row['IDunidad']] = (
                        f"{nombre} ({abrev})" if abrev else nombre
                    )

            cursor.execute(
                """
                SELECT id, razonsocial, apellido, nombres
                FROM proveedores
                WHERE idempresa = %s AND COALESCE(activo, 1) = 1
                ORDER BY COALESCE(NULLIF(razonsocial, ''), CONCAT_WS(' ', apellido, nombres)) ASC
                """,
                (idempresa,),
            )
            for row in cursor.fetchall():
                razon = (row.get('razonsocial') or '').strip()
                nombre_comp = ' '.join(
                    p for p in ((row.get('apellido') or '').strip(), (row.get('nombres') or '').strip()) if p
                )
                etiqueta = razon or nombre_comp or f"Proveedor #{row['id']}"
                catalogos['proveedores'][row['id']] = etiqueta

            cursor.execute(
                """
                SELECT idtipo, Tipo
                FROM tipos
                WHERE idempresa = %s
                ORDER BY Tipo ASC
                """,
                (idempresa,),
            )
            catalogos['tipos'] = {
                row['idtipo']: (row['Tipo'] or '').strip()
                for row in cursor.fetchall()
                if (row.get('Tipo') or '').strip()
            }

        return catalogos
    except Exception as e:
        print(f"Error al obtener catálogos de productos: {e}")
        return catalogos
    finally:
        conexion.close()


def obtener_productos(idempresa):
    conexion = conectar_db()
    if not conexion:
        return []
    try:
        with conexion.cursor() as cursor:
            sql = """
                SELECT a.idarticulo, a.articulo,
                       a.idcategoria, c.categoria AS categoria_nombre,
                       a.idunidad, u.UNIDAD AS unidad_nombre, u.abreviatura AS unidad_abrev,
                       a.idproveedor, p.razonsocial AS proveedor_razon,
                       p.apellido AS proveedor_apellido, p.nombres AS proveedor_nombres,
                       a.idtipo, t.Tipo AS tipo_nombre,
                       a.kg_unidad, a.flete, a.precio1, a.precio2, a.margenstock,
                       a.largo, a.ancho, a.alto, a.pies
                FROM articulos a
                LEFT JOIN categorias c ON c.id_categoria = a.idcategoria AND c.idempresa = a.idempresa
                LEFT JOIN unidades u ON u.IDunidad = a.idunidad AND u.idempresa = a.idempresa
                LEFT JOIN proveedores p ON p.id = a.idproveedor AND p.idempresa = a.idempresa
                LEFT JOIN tipos t ON t.idtipo = a.idtipo AND t.idempresa = a.idempresa
                WHERE a.idempresa = %s
                ORDER BY a.articulo ASC, a.idarticulo DESC
            """
            cursor.execute(sql, (idempresa,))
            filas = cursor.fetchall()
            for fila in filas:
                fila['articulo'] = (fila.get('articulo') or '').strip()
                fila['categoria_display'] = (fila.get('categoria_nombre') or '').strip() or '-'
                fila['unidad_display'] = (
                    (fila.get('unidad_abrev') or '').strip()
                    or (fila.get('unidad_nombre') or '').strip()
                    or '-'
                )
                fila['precio1_display'] = _formatear_moneda(fila.get('precio1'))
                largo = _a_float(fila.get('largo'), 0.0)
                ancho = _a_float(fila.get('ancho'), 0.0)
                alto = _a_float(fila.get('alto'), 0.0)
                if largo or ancho or alto:
                    fila['medidas_display'] = (
                        f"{_formatear_numero(largo)} x {_formatear_numero(ancho)} x {_formatear_numero(alto)}"
                    )
                else:
                    fila['medidas_display'] = '-'
                pies = _a_float(fila.get('pies'), 0.0)
                fila['pies_display'] = _formatear_numero(pies) if pies else '-'
            return filas
    except Exception as e:
        print(f"Error al obtener productos: {e}")
        return []
    finally:
        conexion.close()


def insertar_producto(idempresa, datos, id_usuario=None):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            # idarticulo es PRIMARY KEY sin AUTO_INCREMENT en el esquema original
            cursor.execute("SELECT COALESCE(MAX(idarticulo), 0) + 1 AS next_id FROM articulos")
            next_id = cursor.fetchone()['next_id']

            sql = """
                INSERT INTO articulos (
                    idarticulo, idempresa, articulo, idproveedor, idunidad,
                    kg_unidad, idcategoria, flete, precio1, precio2,
                    idtipo, margenstock, largo, ancho, alto, pies,
                    USUALTA, FALTA
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s,
                    %s, NOW()
                )
            """
            params = (
                next_id,
                idempresa,
                datos['articulo'],
                datos['idproveedor'],
                datos['idunidad'],
                datos['kg_unidad'],
                datos['idcategoria'],
                datos['flete'],
                datos['precio1'],
                datos['precio2'],
                datos['idtipo'],
                datos['margenstock'],
                datos['largo'],
                datos['ancho'],
                datos['alto'],
                datos['pies'],
                id_usuario,
            )
            cursor.execute(sql, params)
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al insertar producto: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


def actualizar_producto(idempresa, idarticulo, datos, id_usuario=None):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            sql = """
                UPDATE articulos
                SET articulo=%s, idproveedor=%s, idunidad=%s, kg_unidad=%s,
                    idcategoria=%s, flete=%s, precio1=%s, precio2=%s,
                    idtipo=%s, margenstock=%s, largo=%s, ancho=%s, alto=%s, pies=%s,
                    USUMODI=%s, FMODI=NOW()
                WHERE idarticulo=%s AND idempresa=%s
            """
            params = (
                datos['articulo'],
                datos['idproveedor'],
                datos['idunidad'],
                datos['kg_unidad'],
                datos['idcategoria'],
                datos['flete'],
                datos['precio1'],
                datos['precio2'],
                datos['idtipo'],
                datos['margenstock'],
                datos['largo'],
                datos['ancho'],
                datos['alto'],
                datos['pies'],
                id_usuario,
                idarticulo,
                idempresa,
            )
            cursor.execute(sql, params)
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al actualizar producto: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


def eliminar_producto(idempresa, idarticulo):
    conexion = conectar_db()
    if not conexion:
        return False
    try:
        with conexion.cursor() as cursor:
            cursor.execute(
                "DELETE FROM articulos WHERE idarticulo=%s AND idempresa=%s",
                (idarticulo, idempresa),
            )
        conexion.commit()
        return True
    except Exception as e:
        print(f"Error al eliminar producto: {e}")
        conexion.rollback()
        return False
    finally:
        conexion.close()


@ui.page('/productos')
def pagina_productos():
    configurar_estilos_productos()

    if not app.storage.user.get('autenticado', False) or not app.storage.user.get('idempresa'):
        ui.navigate.to('/login')
        return

    usuario_actual = app.storage.user.get('usuario', 'Invitado')
    nivel_actual = app.storage.user.get('nivel', 0)
    id_usuario_actual = app.storage.user.get('id_usuario')
    idempresa_actual = app.storage.user['idempresa']
    empresa_actual = app.storage.user.get('empresa_nombre', 'Sin empresa')

    catalogos = obtener_catalogos_productos(idempresa_actual)

    def cerrar_sesion():
        app.storage.user.clear()
        ui.navigate.to('/login')

    # Header corporativo
    with ui.header().classes('bg-primary text-white items-center justify-between px-6 py-3 shadow-md'):
        with ui.row().classes('items-center gap-3'):
            ui.button(icon='arrow_back', on_click=lambda: ui.navigate.to('/')).props('flat dense color=white').classes('text-white mr-2')
            ui.image('/assets/logo.png').classes('w-8 h-8 object-contain bg-white rounded p-0.5')
            ui.label(f"Productos | {empresa_actual}").classes('text-lg font-bold tracking-wide')

        with ui.row().classes('items-center gap-4'):
            ui.label(f"Usuario: {usuario_actual} (Nivel {nivel_actual})").classes('text-sm font-medium')
            ui.button('Cerrar Sesión', on_click=cerrar_sesion).props('flat dense').classes('text-white hover:bg-sky-600')

    with ui.column().classes('w-full p-6 bg-slate-100 min-h-screen gap-4'):
        with ui.row().classes('w-full items-center justify-between flex-wrap gap-4'):
            ui.label('Gestión de Productos').classes('text-2xl font-bold text-slate-800')
            with ui.row().classes('items-center gap-3'):
                buscar_input = ui.input(placeholder='Buscar producto...').props('outlined dense clearable bg-color=white').classes('w-64')
                with buscar_input.add_slot('prepend'):
                    ui.icon('search').classes('text-slate-400')
                ui.button('Nuevo Producto', icon='add', on_click=lambda: abrir_modal_producto()).classes('bg-positive text-white')

        columns = [
            {'name': 'idarticulo', 'label': 'ID', 'field': 'idarticulo', 'required': True, 'sortable': True, 'align': 'left'},
            {'name': 'articulo', 'label': 'Producto', 'field': 'articulo', 'sortable': True, 'align': 'left'},
            {'name': 'categoria_display', 'label': 'Categoría', 'field': 'categoria_display', 'sortable': True, 'align': 'left'},
            {'name': 'unidad_display', 'label': 'Unidad', 'field': 'unidad_display', 'sortable': True, 'align': 'left'},
            {'name': 'medidas_display', 'label': 'L × A × H', 'field': 'medidas_display', 'align': 'left'},
            {'name': 'pies_display', 'label': 'Pies', 'field': 'pies_display', 'sortable': True, 'align': 'right'},
            {'name': 'precio1_display', 'label': 'Precio 1', 'field': 'precio1_display', 'sortable': True, 'align': 'right'},
            {'name': 'acciones', 'label': 'Acciones', 'field': 'acciones', 'align': 'center'},
        ]

        table = ui.table(
            columns=columns,
            rows=[],
            row_key='idarticulo',
            pagination=15,
        ).classes('w-full bg-white shadow-sm rounded')
        table.bind_filter_from(buscar_input, 'value')

        table.add_slot('body-cell-acciones', '''
            <q-td :props="props">
                <q-btn flat round dense color="primary" icon="edit" @click="() => $parent.$emit('editar', props.row)" />
                <q-btn flat round dense color="negative" icon="delete" @click="() => $parent.$emit('eliminar', props.row)" />
            </q-td>
        ''')

        def cargar_datos():
            table.rows = obtener_productos(idempresa_actual)
            table.update()

        estado_modal = {'idarticulo': None}

        with ui.dialog() as modal_producto:
            with ui.card().classes('w-full max-w-2xl p-6'):
                titulo_modal = ui.label('Nuevo Producto').classes('text-xl font-bold text-slate-700 mb-4')

                articulo_input = ui.input('Nombre / Descripción del Producto *').classes('w-full mb-3').props('outlined dense maxlength=60')

                with ui.row().classes('w-full gap-4 mb-3'):
                    categoria_select = ui.select(
                        options=catalogos['categorias'],
                        label='Categoría',
                    ).classes('flex-1').props('outlined dense clearable')
                    unidad_select = ui.select(
                        options=catalogos['unidades'],
                        label='Unidad de Medida',
                    ).classes('flex-1').props('outlined dense clearable')

                with ui.row().classes('w-full gap-4 mb-3'):
                    proveedor_select = ui.select(
                        options=catalogos['proveedores'],
                        label='Proveedor',
                        with_input=True,
                    ).classes('flex-1').props('outlined dense clearable')
                    tipo_select = ui.select(
                        options=catalogos['tipos'],
                        label='Tipo',
                    ).classes('flex-1').props('outlined dense clearable')

                with ui.row().classes('w-full gap-4 mb-3'):
                    precio1_input = ui.number('Precio 1', value=0, format='%.2f', step=0.01).classes('flex-1').props('outlined dense')
                    precio2_input = ui.number('Precio 2', value=0, format='%.2f', step=0.01).classes('flex-1').props('outlined dense')
                    kg_unidad_input = ui.number('Kg / Unidad', value=0, step=1).classes('w-36').props('outlined dense')
                    margenstock_input = ui.number('Margen Stock', value=0, step=1).classes('w-36').props('outlined dense')

                ui.label('Dimensiones').classes('text-xs font-semibold text-slate-500 uppercase tracking-wider mt-1 mb-2')
                with ui.row().classes('w-full gap-4 mb-3'):
                    largo_input = ui.number('Largo', value=0, step=0.01).classes('flex-1').props('outlined dense')
                    ancho_input = ui.number('Ancho', value=0, step=0.01).classes('flex-1').props('outlined dense')
                    alto_input = ui.number('Alto', value=0, step=0.01).classes('flex-1').props('outlined dense')
                    pies_input = ui.number('Pies', value=0, step=0.01).classes('flex-1').props('outlined dense')

                flete_switch = ui.switch('Aplica Flete', value=False)

                with ui.row().classes('w-full justify-end mt-6 gap-2'):
                    ui.button('Cancelar', on_click=modal_producto.close).props('flat text-color=slate-500')

                    def guardar():
                        nombre = (articulo_input.value or '').strip()
                        if not nombre:
                            ui.notify('El nombre del producto es obligatorio', type='warning')
                            return

                        datos = {
                            'articulo': nombre,
                            'idcategoria': categoria_select.value,
                            'idunidad': unidad_select.value,
                            'idproveedor': proveedor_select.value,
                            'idtipo': tipo_select.value,
                            'precio1': _a_float(precio1_input.value, 0.0),
                            'precio2': _a_float(precio2_input.value, 0.0),
                            'kg_unidad': _a_float(kg_unidad_input.value, 0.0),
                            'margenstock': _a_int(margenstock_input.value, 0),
                            'largo': _a_float(largo_input.value, 0.0),
                            'ancho': _a_float(ancho_input.value, 0.0),
                            'alto': _a_float(alto_input.value, 0.0),
                            'pies': _a_float(pies_input.value, 0.0),
                            'flete': 1 if flete_switch.value else 0,
                        }

                        if estado_modal['idarticulo'] is not None:
                            ok = actualizar_producto(
                                idempresa_actual,
                                estado_modal['idarticulo'],
                                datos,
                                id_usuario_actual,
                            )
                            if ok:
                                ui.notify('Producto actualizado correctamente', type='positive')
                                modal_producto.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al actualizar producto', type='negative')
                        else:
                            ok = insertar_producto(idempresa_actual, datos, id_usuario_actual)
                            if ok:
                                ui.notify('Producto creado correctamente', type='positive')
                                modal_producto.close()
                                cargar_datos()
                            else:
                                ui.notify('Error al crear producto', type='negative')

                    ui.button('Guardar', on_click=guardar).classes('bg-primary text-white px-4')

        def abrir_modal_producto(prod=None):
            if prod:
                titulo_modal.text = 'Editar Producto'
                estado_modal['idarticulo'] = prod['idarticulo']
                articulo_input.value = prod.get('articulo') or ''
                categoria_select.value = prod.get('idcategoria') if prod.get('idcategoria') in catalogos['categorias'] else None
                unidad_select.value = prod.get('idunidad') if prod.get('idunidad') in catalogos['unidades'] else None
                proveedor_select.value = prod.get('idproveedor') if prod.get('idproveedor') in catalogos['proveedores'] else None
                tipo_select.value = prod.get('idtipo') if prod.get('idtipo') in catalogos['tipos'] else None
                precio1_input.value = _a_float(prod.get('precio1'), 0.0)
                precio2_input.value = _a_float(prod.get('precio2'), 0.0)
                kg_unidad_input.value = _a_float(prod.get('kg_unidad'), 0.0)
                margenstock_input.value = _a_int(prod.get('margenstock'), 0)
                largo_input.value = _a_float(prod.get('largo'), 0.0)
                ancho_input.value = _a_float(prod.get('ancho'), 0.0)
                alto_input.value = _a_float(prod.get('alto'), 0.0)
                pies_input.value = _a_float(prod.get('pies'), 0.0)
                flete_switch.value = bool(prod.get('flete', 0))
            else:
                titulo_modal.text = 'Nuevo Producto'
                estado_modal['idarticulo'] = None
                articulo_input.value = ''
                categoria_select.value = None
                unidad_select.value = None
                proveedor_select.value = None
                tipo_select.value = None
                precio1_input.value = 0
                precio2_input.value = 0
                kg_unidad_input.value = 0
                margenstock_input.value = 0
                largo_input.value = 0
                ancho_input.value = 0
                alto_input.value = 0
                pies_input.value = 0
                flete_switch.value = False
            modal_producto.open()

        def confirmar_eliminar(prod):
            with ui.dialog() as modal_eliminar:
                with ui.card().classes('p-6'):
                    ui.label('Confirmar Eliminación').classes('text-lg font-bold text-slate-700 mb-2')
                    ui.label(f"¿Estás seguro de que deseas eliminar el producto '{prod['articulo']}'?").classes('text-slate-600')
                    with ui.row().classes('w-full justify-end mt-4 gap-2'):
                        ui.button('Cancelar', on_click=modal_eliminar.close).props('flat')

                        def proceder():
                            if eliminar_producto(idempresa_actual, prod['idarticulo']):
                                ui.notify('Producto eliminado exitosamente', type='positive')
                                cargar_datos()
                            else:
                                ui.notify('Error al eliminar producto', type='negative')
                            modal_eliminar.close()

                        ui.button('Eliminar', on_click=proceder).classes('bg-negative text-white')
            modal_eliminar.open()

        table.on('editar', lambda e: abrir_modal_producto(e.args))
        table.on('eliminar', lambda e: confirmar_eliminar(e.args))

        cargar_datos()
