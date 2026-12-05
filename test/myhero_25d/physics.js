export const RULES = Object.freeze({
  step: 1 / 120, speed: 4.4, gravity: 18, jump: 7.5,
  radius: 0.27, height: 2.15, attackDuration: 0.44, goal: 29.5,
});
export const TERRAIN = Object.freeze([
  Object.freeze({ left: -3, right: 9, bottom: -4, top: 0 }),
  Object.freeze({ left: 11, right: 33, bottom: -4, top: 0 }),
  Object.freeze({ left: 20, right: 22, bottom: 0, top: 0.65 }),
]);
export const COINS = Object.freeze([
  [2.5, 1.1], [5.8, 1.1], [10, 2.4],
  [14.8, 1.1], [21, 2.1], [26, 1.1],
].map(p => Object.freeze(p)));

export function createRun() {
  return {
    status: 'playing', reason: '', time: 0, x: 0, y: 0, z: 0,
    vx: 0, vy: 0, facing: 1, grounded: true, hp: 3,
    invulnerable: 0, knockTime: 0, coyote: 0.08, jumpBuffer: 0,
    attackTime: 0, attackConnected: false, attacks: 0, jumps: 0,
    coins: COINS.map(() => false), enemyX: 17, enemyAlive: true,
  };
}

function overlapsX(x, solid, radius = RULES.radius) {
  return x + radius > solid.left && x - radius < solid.right;
}

export function surfaceBelow(x, y) {
  let surface = null;
  for (const solid of TERRAIN) {
    if (overlapsX(x, solid) && solid.top <= y + 0.04) {
      surface = surface === null ? solid.top : Math.max(surface, solid.top);
    }
  }
  return surface;
}

export function advance(run, input, dt = RULES.step) {
  if (run.status !== 'playing') return;
  if (!Number.isFinite(dt) || dt <= 0 || dt > 1 / 30) throw new Error('Invalid physics step');
  run.time += dt;
  run.invulnerable = Math.max(0, run.invulnerable - dt);
  run.knockTime = Math.max(0, run.knockTime - dt);
  run.attackTime = Math.max(0, run.attackTime - dt);
  run.jumpBuffer = input.jump ? 0.12 : Math.max(0, run.jumpBuffer - dt);
  run.coyote = run.grounded ? 0.08 : Math.max(0, run.coyote - dt);
  const direction = Math.max(-1, Math.min(1, input.move || 0));
  if (direction && run.attackTime === 0 && run.knockTime === 0) run.facing = Math.sign(direction);
  if (input.attack && run.attackTime === 0) {
    run.attackTime = RULES.attackDuration;
    run.attackConnected = false;
    run.attacks++;
  }
  if (run.jumpBuffer > 0 && run.coyote > 0) {
    run.vy = RULES.jump;
    run.grounded = false;
    run.coyote = 0;
    run.jumpBuffer = 0;
    run.jumps++;
  }
  if (run.knockTime === 0) run.vx += (direction * RULES.speed - run.vx) * (1 - Math.exp(-18 * dt));
  let nextX = Math.max(-2.5, Math.min(32, run.x + run.vx * dt));
  for (const solid of TERRAIN) {
    if (run.y >= solid.top - 0.025 || run.y + RULES.height <= solid.bottom + 0.02) continue;
    if (!overlapsX(nextX, solid)) continue;
    if (run.vx > 0 && run.x + RULES.radius <= solid.left + 0.001) nextX = solid.left - RULES.radius;
    if (run.vx < 0 && run.x - RULES.radius >= solid.right - 0.001) nextX = solid.right + RULES.radius;
    if (nextX !== run.x + run.vx * dt) run.vx = 0;
  }
  run.x = nextX;
  const beforeY = run.y;
  run.vy -= RULES.gravity * dt;
  let nextY = run.y + run.vy * dt;
  run.grounded = false;
  for (const solid of TERRAIN) {
    if (!overlapsX(run.x, solid, RULES.radius - 0.02)) continue;
    if (run.vy <= 0 && beforeY >= solid.top - 0.025 && nextY <= solid.top) {
      nextY = solid.top;
      run.vy = 0;
      run.grounded = true;
    }
    if (run.vy > 0 && beforeY + RULES.height <= solid.bottom && nextY + RULES.height > solid.bottom) {
      nextY = solid.bottom - RULES.height;
      run.vy = 0;
    }
  }
  run.y = nextY;
  run.z = 0;
  COINS.forEach(([x, y], i) => {
    if (!run.coins[i] && Math.abs(x - run.x) < RULES.radius + 0.24 &&
        y + 0.24 > run.y && y - 0.24 < run.y + RULES.height) run.coins[i] = true;
  });
  run.enemyX = 17 + Math.sin(run.time * 0.8);
  if (run.enemyAlive && run.invulnerable === 0 && Math.abs(run.enemyX - run.x) < 0.77 &&
      run.y < 1.0 && run.y + RULES.height > 0.1) {
    run.hp--;
    run.invulnerable = 1.2;
    run.knockTime = 0.22;
    run.vx = run.x <= run.enemyX ? -4 : 4;
    run.vy = 4;
    run.grounded = false;
  }
  if (run.y < -3.5 || run.hp <= 0) {
    run.status = 'dead';
    run.reason = run.hp <= 0 ? 'enemy' : 'pit';
  } else if (run.x >= RULES.goal && run.grounded) {
    run.status = 'clear';
  }
}

// Only the rendered sword bounds can hit; no extra invisible reach is added.
export function hitWithSword(run, blade) {
  const elapsed = RULES.attackDuration - run.attackTime;
  if (run.status !== 'playing' || !run.enemyAlive || run.attackConnected ||
      run.attackTime <= 0 || elapsed < 0.09 || elapsed > 0.36) return false;
  if ((run.enemyX - run.x) * run.facing < 0) return false;
  if (blade.maxX < run.enemyX - 0.5 || blade.minX > run.enemyX + 0.5 ||
      blade.maxY < 0.055 || blade.minY > 1.08 || blade.maxZ < -0.475 || blade.minZ > 0.475) return false;
  run.enemyAlive = false;
  run.attackConnected = true;
  return true;
}
