function startTimer(duration) {
    let timeLeft = duration;
    let timerDisplay = document.getElementById("timer");

    let interval = setInterval(() => {
        let minutes = Math.floor(timeLeft / 60);
        let seconds = timeLeft % 60;

        timerDisplay.innerText = minutes + ":" + seconds;

        if (timeLeft <= 0) {
            clearInterval(interval);
            document.getElementById("quizForm").submit();
        }

        timeLeft--;
    }, 1000);
}