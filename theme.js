function applyTheme(mode){

    if(mode === "dark"){

        document.body.classList.add("dark-theme");

        localStorage.setItem("theme","dark");

    }
    else{

        document.body.classList.remove("dark-theme");

        localStorage.setItem("theme","light");

    }

}


// Page load thay tyare saved theme apply karva mate

window.onload = function(){

    let savedTheme = localStorage.getItem("theme");


    if(savedTheme === "dark"){

        document.body.classList.add("dark-theme");

    }
    else{

        document.body.classList.remove("dark-theme");

    }

}