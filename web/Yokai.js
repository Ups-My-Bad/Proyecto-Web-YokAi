import axios from "axios";
 
function addYokaiNode(name) {
    const Yokais = document.getElementById('Yokais');
 
    const item = document.createElement('li');
    item.className = 'list-group-item';
    item.appendChild(document.createTextNode(name));
    yokaiUI.appendChild(item);
};
 
window.readYokais = function() { /* hayq ue termianr esto */
    axios.get('http://localhost:8080/Yokais')
        .then((response) => {
            const Yokaislist = response.data;
 
            Object.keys(Yokaislist).forEach(YokaiName => {
                addYokaiNode(YokaiName);
            });
        });
};