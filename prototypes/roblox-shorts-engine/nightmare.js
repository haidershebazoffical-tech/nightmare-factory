// Prompt-driven 12-second horror prototype for Nightmare Factory.
// The scene directions below are the runtime translation of roblox_prompt_engine.py:
// each beat has a distinct subject, action, composition, camera move and lighting cue.
import { setThree, T, Classic, world, grade, renderShot, loadFonts, box, direct, captions } from '../lib/blocky/index.js'

const SHOTS = [
  {
    framing: 'wide establishing shot',
    camera: [[0, 5.4, 14], [0, 2.2, 0], 52],
    hero: [0, 0, 2.2, 180],
    shadow: [0, 0, -8, 0],
    action: 'Noah stands beneath the street lamp, looks down the empty road, then shifts his gaze toward the sound.',
    emotion: 'worried',
    light: '#8ca9d8',
  },
  {
    framing: 'medium phone insert',
    camera: [[3.5, 3.2, 10], [0.2, 2.0, 1], 42],
    hero: [-1.0, 0, 2.0, 145],
    shadow: [0, 0, -8, 0],
    action: 'Noah raises a glowing phone; his head tilts down and his free hand hesitates.',
    emotion: 'uneasy',
    light: '#9dc8ff',
  },
  {
    framing: 'over shoulder reveal',
    camera: [[-3.8, 3.8, 9.5], [0, 2.1, -1.5], 44],
    hero: [-0.5, 0, 2.0, 165],
    shadow: [2.4, 0, -4.8, 0],
    action: 'The phone displays a warning; Noah slowly raises his eyes without turning around.',
    emotion: 'scared',
    light: '#6f8dbd',
  },
  {
    framing: 'tight reaction close-up',
    camera: [[1.8, 3.0, 7.5], [0, 2.2, 2], 34],
    hero: [0, 0, 2.0, 190],
    shadow: [1.3, 0, -1.2, 0],
    action: 'Noah freezes; the tall visitor glides one measured step closer behind him.',
    emotion: 'terrified',
    light: '#c4d8ff',
  },
  {
    framing: 'low angle final two-character reveal',
    camera: [[-0.8, 2.6, 8.2], [0, 2.0, 2.8], 36],
    hero: [0, 0, 2.0, 180],
    shadow: [0.45, 0, 0.3, 0],
    action: 'The visitor reaches toward Noah while Noah remains rigid; hold the reveal for the final beat.',
    emotion: 'shock',
    light: '#e0e9ff',
  },
]

export default {
  async create({ THREE, scene }) {
    setThree(THREE)
    await loadFonts()
    const w = world({ kind: 'suburb', theme: 'night', seed: 91 })
    scene.add(w.root)
    scene.fog = w.fog

    // A cold street lamp gives the same recognizable lighting anchor in every shot.
    const lamp = new T.Group()
    box(lamp, 0.22, 8, 0.22, '#171b27', 0, 4, 0)
    box(lamp, 2.2, 0.18, 0.18, '#242b3a', 0.95, 7.7, 0)
    const glow = new T.PointLight('#8ca9d8', 42, 24)
    glow.position.set(1.7, 7.3, 0)
    lamp.add(glow)
    scene.add(lamp)

    const hero = Classic({
      name: 'Noah', skin: '#d8ad8d',
      top: { kind: 'hoodie', color: '#25354b' },
      pants: { kind: 'plain', color: '#20232c' },
      hair: { style: 'swept', color: '#211b19' }, seed: 17
    })
    const shadow = Classic({
      name: 'The Visitor', skin: '#101018',
      top: { kind: 'hoodie', color: '#090b12' },
      pants: { kind: 'plain', color: '#05060a' },
      hair: { style: 'none' }, scale: 1.12, seed: 29
    })
    scene.add(hero.root, shadow.root)
    return { hero, shadow, mood: w.mood, lamp, glow }
  },

  update(env) {
    const { state: S, index: k, raw } = env
    const d = direct(env, [S.hero, S.shadow])
    const shot = SHOTS[Math.min(k, SHOTS.length - 1)]
    const [hx, hy, hz, hyaw] = shot.hero
    const [sx, sy, sz, syaw] = shot.shadow

    d.show(S.hero, hx, hy, hz, hyaw, shot.emotion)
    if (k === 0 || k === 1) {
      S.shadow.root.visible = false
    } else {
      d.show(S.shadow, sx, sy, sz, syaw, k === 4 ? 'angry' : 'scared')
    }

    // Camera framing deliberately changes with the narrative beat.
    const [position, target, fov] = shot.camera
    d.cam(position, target, fov, null)

    // The avatar remains active in every beat; mouth motion follows the narration.
    d.talk(S.hero)
    if (k === 3) {
      S.shadow.root.position.z += Math.min(0.7, raw * 0.25)
    }
    if (k === 4) {
      S.shadow.root.position.x += Math.sin(raw * Math.PI) * 0.08
    }

    S.glow.color.set(shot.light)
    S.mood('night', [0, 0, 0])
    d.done()
  },

  render({ renderer, scene, camera, state }) {
    renderShot(renderer, scene, camera, { dof: state.dof, screenBlur: state.screenBlur ?? 0 })
  },

  overlay(env) {
    grade(env.ctx, env.W, env.H, { look: env.state.tone ?? 'night' })
    captions(env)
  }
}
