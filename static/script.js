const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");

function appendMessage(message, sender) {

    const div = document.createElement("div");

    div.className = sender === "user"
        ? "user-message"
        : "bot-message";

    if (sender === "bot") {

        div.innerHTML = marked.parse(message);

    } else {

        div.textContent = message;

    }

    chatBox.appendChild(div);

    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage(){

    const message=userInput.value.trim();

    if(message==="") return;

    appendMessage(message,"user");

    userInput.value="";

    const typing=document.createElement("div");

    typing.className="bot-message";

    typing.id="typing";

    typing.innerHTML="🤖 Thinking...";

    chatBox.appendChild(typing);

    chatBox.scrollTop=chatBox.scrollHeight;

    try{

        const response=await fetch("/chat",{

            method:"POST",

            headers:{

                "Content-Type":"application/json"

            },

            body:JSON.stringify({

                message:message

            })

        });

        const data=await response.json();

        typing.remove();

        appendMessage(data.response,"bot");

    }

    catch(error){

        typing.remove();

        appendMessage("❌ Server Error","bot");

    }

}

function sendSuggestion(text){

    userInput.value=text;

    sendMessage();

}

function clearChat(){

    chatBox.innerHTML=`

    <div class="bot-message">

    👋 <b>Chat cleared.</b>

    <br><br>

    Ask me anything about Suganthi Hospital.

    </div>

    `;

}

userInput.addEventListener("keypress",function(e){

    if(e.key==="Enter"){

        sendMessage();

    }

});