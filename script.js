// LOGIN

const loginForm = document.getElementById("loginForm");

if(loginForm){

loginForm.addEventListener("submit", async function(e){

    e.preventDefault();

    const nome =
    document.getElementById("nome").value;

    const email =
    document.getElementById("email").value;

    const telefone =
    document.getElementById("telefone").value;

    const resposta = await fetch("/api/login", {

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({
            nome,
            email,
            telefone
        })

    });

    const dados = await resposta.json();

    if(dados.sucesso){

        window.location.href = "/site";

    }else{

        alert(dados.erro);

    }

});

}

// LOGOUT

function logout(){

window.location.href = "/logout";

}