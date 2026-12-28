// Original 12-second horror proof-of-concept for Nightmare Factory.
// Built with the upstream Roblox Shorts Engine blocky 3D runtime.
import { setThree, T, Classic, world, grade, renderShot, loadFonts, box, direct, captions } from '../lib/blocky/index.js'

export default {
  async create({ THREE, scene }) {
    setThree(THREE)
    await loadFonts()
    const w = world({ kind: 'suburb', theme: 'night', seed: 91 })
    scene.add(w.root)
    scene.fog = w.fog

    // A dim street lamp and a small pool of cold light establish the horror mood.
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
    return { hero, shadow, mood: w.mood }
  },

  update(env) {
    const { state: S, globalT: t, index: k, raw } = env
    const d = direct(env, [S.hero, S.shadow])
    S.shadow.root.visible = false

    if (k === 0) {
      d.show(S.hero, 0, 0, 5, 180, 'worried')
      d.shot('wide', S.hero)
      d.talk(S.hero)
      S.state = { tone: 'night' }
    } else if (k === 1) {
      d.show(S.hero, 0, 0, 5, 180, 'scared')
      d.cam([0, 5.2, 13], [0, 2.2, -3], 48, null)
      d.allowEmpty()
    } else if (k === 2) {
      d.show(S.hero, 0, 0, 5, 180, 'shock')
      d.show(S.shadow, 0, 0, -5.5, 0, 'angry')
      d.cam([3.8, 4.2, 12], [0, 2.4, -3], 48, null)
    } else if (k === 3) {
      d.show(S.hero, 0, 0, 5, 180, 'scared')
      d.show(S.shadow, 0, 0, -5.5 + Math.min(8, raw * 3.2), 0, 'angry')
      d.cam([1.5, 3.8, 11], [0, 2.2, 2], 43, null)
    } else {
      d.show(S.hero, 0, 0, 5, 180, 'shock')
      d.show(S.shadow, 0, 0, 1.3, 0, 'angry')
      d.cam([0.3, 4.1, 10.5], [0, 2.4, 4.3], 36, null)
    }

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

// Prototype workflow trigger: verify the latest isolated engine build.
