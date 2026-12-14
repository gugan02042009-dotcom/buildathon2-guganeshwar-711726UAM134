
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const scoreDisplay = document.getElementById("score");
const statusDisplay = document.getElementById("gameStatus");
const startButton = document.getElementById("startBtn");

const cell = 20;
const grid = canvas.width / cell;

let snake;
let food;
let direction;
let nextDirection;
let score;
let timer;
let running = false;
let saved = false;

function createFood() {
    let position;

    do {
        position = {
            x: Math.floor(Math.random() * grid),
            y: Math.floor(Math.random() * grid)
        };
    } while (
        snake.some(part =>
            part.x === position.x &&
            part.y === position.y
        )
    );

    return position;
}

function draw() {
    ctx.fillStyle = "#050a12";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Draw grid
    ctx.strokeStyle = "#142238";

    for (let i = 0; i <= canvas.width; i += cell) {
        ctx.beginPath();
        ctx.moveTo(i, 0);
        ctx.lineTo(i, canvas.height);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(0, i);
        ctx.lineTo(canvas.width, i);
        ctx.stroke();
    }

    // Draw food
    ctx.fillStyle = "#f43f5e";
    ctx.fillRect(
        food.x * cell + 2,
        food.y * cell + 2,
        cell - 4,
        cell - 4
    );

    // Draw snake
    snake.forEach((part, index) => {
        ctx.fillStyle = index === 0 ? "#38bdf8" : "#22c55e";

        ctx.fillRect(
            part.x * cell + 1,
            part.y * cell + 1,
            cell - 2,
            cell - 2
        );
    });
}

function startGame() {
    clearInterval(timer);

    snake = [
        { x: 10, y: 10 },
        { x: 9, y: 10 },
        { x: 8, y: 10 }
    ];

    direction = { x: 1, y: 0 };
    nextDirection = { x: 1, y: 0 };

    score = 0;
    saved = false;
    running = true;

    scoreDisplay.textContent = score;
    statusDisplay.textContent = "Game running!";
    startButton.textContent = "RESTART GAME";

    food = createFood();
    draw();

    timer = setInterval(update, 120);
}

function update() {
    direction = nextDirection;

    const head = {
        x: snake[0].x + direction.x,
        y: snake[0].y + direction.y
    };

    // Wall collision
    if (
        head.x < 0 ||
        head.y < 0 ||
        head.x >= grid ||
        head.y >= grid
    ) {
        endGame();
        return;
    }

    const eating =
        head.x === food.x && head.y === food.y;

    // Check collision with snake
    const body = eating ? snake : snake.slice(0, -1);

    if (body.some(part =>
        part.x === head.x && part.y === head.y
    )) {
        endGame();
        return;
    }

    snake.unshift(head);

    if (eating) {
        score += 10;
        scoreDisplay.textContent = score;
        food = createFood();
    } else {
        snake.pop();
    }

    draw();
}

function endGame() {
    running = false;
    clearInterval(timer);

    statusDisplay.textContent =
        "GAME OVER! Final score: " + score;

    saveScore();
}

async function saveScore() {
    if (saved) return;
    saved = true;

    statusDisplay.textContent += " Saving score...";

    try {
        const response = await fetch("/api/score", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ score: score })
        });

        if (!response.ok) {
            throw new Error("Could not save score.");
        }

        statusDisplay.textContent =
            "GAME OVER! Score saved: " + score;

    } catch (error) {
        statusDisplay.textContent =
            "GAME OVER! Score: " + score +
            ". " + error.message;
    }
}

document.addEventListener("keydown", function(event) {
    const keys = [
        "ArrowUp", "ArrowDown",
        "ArrowLeft", "ArrowRight"
    ];

    if (keys.includes(event.key)) {
        event.preventDefault();
    }

    if (!running) return;

    if (event.key === "ArrowUp" && direction.y !== 1) {
        nextDirection = { x: 0, y: -1 };
    }

    if (event.key === "ArrowDown" && direction.y !== -1) {
        nextDirection = { x: 0, y: 1 };
    }

    if (event.key === "ArrowLeft" && direction.x !== 1) {
        nextDirection = { x: -1, y: 0 };
    }

    if (event.key === "ArrowRight" && direction.x !== -1) {
        nextDirection = { x: 1, y: 0 };
    }
});

startButton.addEventListener("click", startGame);

// Initial screen
snake = [{ x: 10, y: 10 }];
food = { x: 15, y: 10 };
draw();
