const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const smooth = t => t * t * (3 - 2 * t);
export function solveLeg(forward, down, length = .22) {
  const distance = clamp(Math.hypot(forward, down), .04, length * 1.999);
  const bend = Math.acos(clamp(distance / (2 * length), -1, 1));
  const hip = Math.atan2(-forward, down) - bend, knee = 2 * bend;
  return { hip, knee, foot: -hip - knee };
}
export function sampleMotion(run, phase, landingAge) {
  const moving = clamp(Math.abs(run.vx) / 4.4, 0, 1);
  const landing = run.grounded && landingAge < .20 ? Math.sin(Math.PI * landingAge / .20) : 0;
  const bob = run.grounded ? .01 - .05 * moving - .016 * moving * Math.cos(phase * 2) - landing * .035 : -.02;
  const legs = {};
  for (const [side, offset] of [['L', 0], ['R', .5]]) {
    const cycle = ((phase / (2 * Math.PI) + offset) % 1 + 1) % 1;
    let forward = 0, height = .10;
    if (run.grounded) {
      if (cycle < .42) forward = (.252 - cycle / .42 * .504) * moving;
      else { const t = (cycle - .42) / .58; forward = (-.252 + .504 * smooth(t)) * moving; height += Math.sin(Math.PI * t) * .15 * moving; }
    } else { forward = side === 'L' ? .13 : -.10; height = run.vy > 0 ? .23 : .15; }
    legs[side] = solveLeg(forward, .52 + bob - height);
  }
  const t = 1 - run.attackTime / .44;
  let swing = 0;
  if (run.attackTime > 0) {
    if (t < .25) swing = -1.35 * smooth(t / .25);
    else if (t < .72) swing = -1.35 + 2.2 * smooth((t - .25) / .47);
    else swing = .85 * (1 - smooth((t - .72) / .28));
  }
  return { bob, legs, swing,
    lean: run.attackTime > 0 ? .12 * Math.sin(Math.PI * t) : .07 * moving,
    twist: run.attackTime > 0 ? -.18 * Math.sin(Math.PI * t * 2) : 0,
    leftArm: -.38 * Math.sin(phase) * moving + (run.grounded ? 0 : -.5),
    rightArm: run.attackTime > 0 ? swing : .38 * Math.sin(phase) * moving,
  };
}
