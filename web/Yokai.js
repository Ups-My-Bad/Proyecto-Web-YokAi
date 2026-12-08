import axios from 'axios';

const URL = 'http://localhost:8080/Yokais';

let yokaiActual = null;    // Yokai cuya información estamos viendo
let yokaiEnEdicion = null; // Nombre del Yokai que estamos editando (o null si no)
let datosIniciales = '';   // Cómo estaba el formulario al empezar a editar

/* =============== Formulario =============== */

// Lee los valores del formulario
function leerFormulario() {
    return {
        Nombre: document.getElementById('Nombre').value,
        Tribu: document.getElementById('Tribu').value,
        Rango: document.getElementById('Rango').value,
        FechaAnadido: document.getElementById('FechaAnadido').value,
        Animaximum: document.getElementById('Animaximum').value,
        Numero: document.getElementById('Numero').value,
        Altura: document.getElementById('Altura').value,
        Legendario: document.getElementById('Legendario').checked
    };
}

// Rellena el formulario con los datos de un Yokai (para editarlo)
function escribirFormulario(datos) {
    document.getElementById('Nombre').value = datos.Nombre || '';
    document.getElementById('Tribu').value = datos.Tribu || '';
    document.getElementById('Rango').value = datos.Rango || '';
    document.getElementById('FechaAnadido').value = datos.FechaAnadido || '';
    document.getElementById('Animaximum').value = datos.Animaximum || '';
    document.getElementById('Numero').value = datos.Numero || '';
    document.getElementById('Altura').value = datos.Altura || '';
    document.getElementById('Legendario').checked = (datos.Legendario === 'true');
}

// Convierte el formulario en un texto para poder comparar si ha cambiado algo
function formaDeComparar() {
    const d = leerFormulario();
    return [d.Nombre, d.Tribu, d.Rango, d.FechaAnadido, d.Animaximum, d.Numero, d.Altura, d.Legendario].join('|');
}

// Muestra el mensaje de error que manda el servidor (o uno por defecto)
function avisarError(err, textoPorDefecto) {
    const mensaje = err.response && err.response.data ? err.response.data.error : null;
    alert(mensaje || textoPorDefecto);
}

// El formulario tiene dos botones de submit ("Añadir Yokai" y "Actualizar"),
// así que decide a dónde va el submit según si estamos editando o no
window.guardarYokai = function () {
    if (yokaiEnEdicion) {
        actualizarYokai();
    } else {
        addYokai();
    }
};

// AÑADIR: guarda en la base de datos y la tarjeta nueva aparece al final de la lista
window.addYokai = function () {
    const datos = leerFormulario();

    if (datos.Nombre === '') {
        alert('El nombre es un campo obligatorio');
        return;
    }

    axios.post(URL, datos)
        .then(() => {
            anadirTarjeta(datos.Nombre);
            document.querySelector('.form-yokai').reset();
        })
        .catch((err) => avisarError(err, 'No se pudo añadir el Yokai'));
};

/* =============== Tarjetas =============== */

// Crea una tarjeta igual que las del HTML (con Borrar e Info) y la añade al final
function anadirTarjeta(Nombre) {
    const tarjeta = document.createElement('div');
    tarjeta.className = 'yokai-card';
    tarjeta.innerHTML = `
        <div class="yokai-card-content">
            <h2>${Nombre}</h2>
            <div class="yokai-sin-imagen">👾</div>
        </div>
        <div class="yokai-card-actions">
            <button type="button" class="btn-yokai-delete">Borrar</button>
            <button type="button" class="btn-yokai-edit">Info</button>
        </div>
    `;
    document.querySelector('.yokai-section').appendChild(tarjeta);
}

// Un solo "oyente" para los botones Borrar e Info de todas las tarjetas
// (las que ya estaban en el HTML y las que se añadan después)
document.addEventListener('click', (evento) => {
    const boton = evento.target;

    if (!boton.classList.contains('btn-yokai-delete') && !boton.classList.contains('btn-yokai-edit')) {
        return;
    }

    const tarjeta = boton.closest('.yokai-card');
    const Nombre = tarjeta.querySelector('h2').textContent.trim();

    if (boton.classList.contains('btn-yokai-delete')) {
        borrarYokai(Nombre, tarjeta);
    } else {
        mostrarInfo(Nombre);
    }
});

// BORRAR: lo borra de la base de datos y desaparece la tarjeta
window.borrarYokai = function (Nombre, tarjeta) {
    axios.delete(URL + '/' + encodeURIComponent(Nombre))
        .then(() => {
            tarjeta.remove();
        })
        .catch((err) => avisarError(err, 'No se pudo borrar el Yokai'));
};

/* =============== Vista de información (otra sección de la misma página) =============== */

// INFO: carga los datos del Yokai, los muestra y cambia a la sección de información
window.mostrarInfo = function (Nombre) {
    axios.get(URL + '/' + encodeURIComponent(Nombre))
        .then((response) => {
            const datos = response.data;
            yokaiActual = datos.Nombre;

            document.getElementById('infoTitulo').textContent = 'Información de ' + datos.Nombre;
            document.getElementById('infoTribu').textContent = datos.Tribu || '—';
            document.getElementById('infoRango').textContent = datos.Rango || '—';
            document.getElementById('infoFecha').textContent = datos.FechaAnadido || '—';
            document.getElementById('infoAnimaximum').textContent = datos.Animaximum || '—';
            document.getElementById('infoNumero').textContent = datos.Numero || '—';
            document.getElementById('infoAltura').textContent = datos.Altura || '—';
            document.getElementById('infoLegendario').textContent = (datos.Legendario === 'true') ? 'Sí' : 'No';

            cambiarVista('info');
        })
        .catch((err) => avisarError(err, 'No se pudo cargar la información'));
};

// Muestra u oculta secciones de la misma página (como pasar de una "página" a otra del documento)
function cambiarVista(vista) {
    const vistaInfo = document.getElementById('vistaInfo');
    const formulario = document.querySelector('.gestion-yokais');
    const tarjetas = document.querySelector('.yokai-section');

    if (vista === 'info') {
        vistaInfo.classList.remove('oculto');
        formulario.classList.add('oculto');
        tarjetas.classList.add('oculto');
    } else {
        vistaInfo.classList.add('oculto');
        formulario.classList.remove('oculto');
        tarjetas.classList.remove('oculto');
    }
}

// VOLVER: vuelve a la sección de la lista y el formulario
window.volverAlaLista = function () {
    cambiarVista('lista');
};

/* =============== Edición =============== */

// EDITAR (botón de la vista de información): rellena el formulario con el Yokai
// y vuelve a la sección del formulario para poder cambiar lo que quieras
window.editarYokai = function () {
    axios.get(URL + '/' + encodeURIComponent(yokaiActual))
        .then((response) => {
            const datos = response.data;
            yokaiEnEdicion = datos.Nombre;

            escribirFormulario(datos);
            datosIniciales = formaDeComparar();

            document.getElementById('btnAnadir').classList.add('oculto');
            document.getElementById('btnActualizar').classList.add('oculto'); // aparece cuando hay cambios
            cambiarVista('lista');
        })
        .catch((err) => avisarError(err, 'No se pudo cargar el Yokai'));
};

// Si estamos editando y cambia cualquier campo, aparece el botón "Actualizar";
// si se vuelve a dejar todo como estaba, el botón se vuelve a ocultar
document.querySelector('.form-yokai').addEventListener('input', () => {
    if (!yokaiEnEdicion) {
        return;
    }
    const hayCambios = formaDeComparar() !== datosIniciales;
    document.getElementById('btnActualizar').classList.toggle('oculto', !hayCambios);
});

// ACTUALIZAR: guarda los cambios en la base de datos y vuelve a la información ya actualizada
window.actualizarYokai = function () {
    const datos = leerFormulario();

    if (datos.Nombre === '') {
        alert('El nombre es un campo obligatorio');
        return;
    }

    axios.put(URL + '/' + encodeURIComponent(yokaiEnEdicion), datos)
        .then(() => {
            yokaiEnEdicion = null;
            document.getElementById('btnAnadir').classList.remove('oculto');
            document.getElementById('btnActualizar').classList.add('oculto');
            document.querySelector('.form-yokai').reset();
            mostrarInfo(datos.Nombre);
        })
        .catch((err) => avisarError(err, 'No se pudo actualizar el Yokai'));
};
