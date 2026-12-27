USE tournament;

-- Create 24 users

INSERT INTO tournament.users
(
    user_id,
    username,
    credit,
    last_activity
)
SELECT
    concat('demo-u', toString(number + 1)),

    [
        'Alexander', 'Maria', 'Ivan', 'Victoria',
        'Daniel', 'Elena', 'Martin', 'Sofia',
        'Nikola', 'Gabriela', 'Georgi', 'Simona',
        'Petar', 'Kristina', 'Boris', 'Anna',
        'Stefan', 'Michaela', 'Dimitar', 'Laura',
        'Kalin', 'Diana', 'Victor', 'Emilia'
    ][number + 1],

    toFloat32(100 + (number * 137) % 5000),

    now('UTC') - toIntervalHour(number * 3)

FROM numbers(24);


-- Create 1200 events over approximately 30 days

INSERT INTO tournament.events
(
    event_id,
    timestamp,
    winner_id,
    type
)
SELECT
    concat('demo-e', toString(number + 1)),

    now('UTC') - toIntervalMinute(number * 36),

    concat(
        'demo-u',
        toString(
            multiIf(
                number % 10 = 0, 1,
                number % 10 = 1, 2,
                number % 10 = 2, 3,
                1 + cityHash64(number) % 20
            )
        )
    ),

    ['duel', 'team_match', 'final'][1 + number % 3]

FROM numbers(1200);


-- Verify users

SELECT
    count() AS total_users,
    round(avg(credit), 2) AS average_credit,
    min(credit) AS minimum_credit,
    max(credit) AS maximum_credit
FROM tournament.users;


-- Verify events

SELECT
    count() AS total_events,
    uniqExact(winner_id) AS unique_winners,
    uniqExact(type) AS event_types
FROM tournament.events;


-- Statistics by event type

SELECT
    type,
    count() AS total_events,
    uniqExact(winner_id) AS unique_winners
FROM tournament.events
GROUP BY type
ORDER BY total_events DESC;


-- Daily statistics

SELECT
    toDate(timestamp, 'UTC') AS day,
    count() AS events,
    uniqExact(winner_id) AS unique_winners
FROM tournament.events
GROUP BY day
ORDER BY day DESC;


-- Top 10 players by wins

SELECT
    u.user_id,
    u.username,
    u.credit,
    count() AS wins
FROM tournament.users AS u
INNER JOIN tournament.events AS e
    ON u.user_id = e.winner_id
GROUP BY
    u.user_id,
    u.username,
    u.credit
ORDER BY wins DESC
LIMIT 10;


-- Top 10 players by credit

SELECT
    username,
    credit
FROM tournament.users
ORDER BY credit DESC
LIMIT 10;


-- Users without wins

SELECT
    user_id,
    username,
    credit
FROM tournament.users
WHERE user_id NOT IN
(
    SELECT DISTINCT winner_id
    FROM tournament.events
)
ORDER BY username;


-- Most recent events with winner information

SELECT
    e.event_id,
    e.timestamp,
    e.type,
    u.username AS winner,
    u.credit
FROM tournament.events AS e
INNER JOIN tournament.users AS u
    ON e.winner_id = u.user_id
ORDER BY e.timestamp DESC
LIMIT 10;