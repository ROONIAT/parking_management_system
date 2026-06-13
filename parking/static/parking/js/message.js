setTimeout(function() {
    let messages = document.querySelectorAll('.message-box');
    messages.forEach(function(msg) {
        msg.style.transition = "opacity 0.5s ease";
        msg.style.opacity = "0";
            
        setTimeout(function() {
            msg.remove();
        }, 500); 
    });
}, 3000);