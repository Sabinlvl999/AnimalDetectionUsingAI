async function loadAnimals(){

    const res=await fetch("/current_animals");

    const data=await res.json();

    let html="";

    for(let animal in data){

        html+=`<p>${animal}: ${data[animal]}</p>`;

    }

    document.getElementById("animalList").innerHTML=html;

}


async function loadTotal(){

    const res=await fetch("/detection_count");

    const data=await res.json();

    document.getElementById("totalCount").innerHTML=data.count;

}



setInterval(()=>{

    loadAnimals();

    loadTotal();

},3000);



document.getElementById("captureBtn").onclick=async()=>{

    await fetch("/capture");

    alert("Snapshot Saved.");

};



document.getElementById("resetBtn").onclick=async()=>{

    await fetch("/reset_counts",{

        method:"POST"

    });

};



document.getElementById("cameraBtn").onclick=async()=>{

    const res=await fetch("/toggle_camera",{

        method:"POST"

    });

    const data=await res.json();

    const btn = document.getElementById("cameraBtn");
    const img = document.getElementById("videoFeed");
    
    if (data.enabled) {
    
        btn.innerHTML = "Camera OFF";
    
        // Force a completely new stream
        img.src = "";
        setTimeout(() => {
            img.src = "/video_feed?t=" + Date.now();
        }, 300);
    
    } else {
    
        btn.innerHTML = "Camera ON";
    
        img.src = "";
    }

};