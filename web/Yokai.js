import axios from 'axios';

function addYokaiNode(Nombre) {
    const YokaisUI = document.getElementById('Yokais');

    const item = document.createElement('li');
    item.className = 'list-group-item';
    item.appendChild(document.createTextNode(Nombre));

    const button = document.createElement('button');
    button.className = 'btn-close';
    button.onclick = function () {
        removeYokai(Nombre, item);
    };
    item.appendChild(button);

    YokaisUI.appendChild(item);
}

window.readYokais = function () {
    axios.get('http://localhost:8080/Yokais')
        .then((response) => {
            const YokaisList = response.data;
            const YokaisUI = document.getElementById('Yokais');

            if (YokaisUI) {
                YokaisUI.replaceChildren();
            }

            Object.keys(YokaisList).forEach((Nombre) => {
                addYokaiNode(Nombre);
            });
        })
        .catch(() => {
            alert('No se pudo conectar con el servidor');
        });
};

window.addYokai = function () {
    const Nombre = document.getElementById('Nombre').value;
    const Tribu = document.getElementById('Tribu').value;
    const Rango = document.getElementById('Rango').value;
    const FechaAnadido = document.getElementById('FechaAnadido').value;
    const Animaximum = document.getElementById('Animaximum').value;
    const Numero = document.getElementById('Numero').value;
    const Altura = document.getElementById('Altura').value;
    const Legendario = document.getElementById('Legendario').checked;

    if (Nombre === '') {
        alert('El nombre es un campo obligatorio');
        return;
    }

    axios.post('http://localhost:8080/Yokais', {
        Nombre: Nombre,
        Tribu: Tribu,
        Rango: Rango,
        FechaAnadido: FechaAnadido,
        Animaximum: Animaximum,
        Numero: Numero,
        Altura: Altura,
        Legendario: Legendario
    }).then(() => {
        addYokaiNode(Nombre);
    }).catch((err) => {
        const mensaje = err.response && err.response.data ? err.response.data.error : null;
        alert(mensaje || 'No se pudo añadir el Yokai');
    });
};

window.removeYokai = function (Nombre, item) {
    axios.delete('http://localhost:8080/Yokais/' + encodeURIComponent(Nombre))
        .then(() => {
            item.remove();
            console.log(Nombre + ' ha sido eliminado');
        })
        .catch((err) => {
            const mensaje = err.response && err.response.data ? err.response.data.error : null;
            alert(mensaje || 'No se pudo borrar el Yokai');
        });
};

// Cargar la lista de Yokais cuando se abre la página
readYokais();