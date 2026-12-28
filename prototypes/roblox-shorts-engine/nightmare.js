// Prompt-driven 16-second bedroom horror prototype.
// Every pose is derived from the current beat; no transform accumulates across frames.
import { setThree, T, Classic, indoor, grade, renderShot, loadFonts, direct, captions } from '../lib/blocky/index.js'

export default {
  async create({ THREE, scene }) {
    setThree(THREE)
    await loadFonts()

    // indoor() returns the THREE.Group itself, not a wrapper object.
    // Its built-in point lights provide the bedroom's night lighting.
    const room = indoor({ kind: 'bedroom', at: [200, 0, 0], seed: 91, night: true })
    scene.add(room)

    const hero = Classic({
      name: 'Daniel', skin: '#b98b68',
      top: { kind: 'hoodie', color: '#303744' },
      pants: { kind: 'plain', color: '#171a20' },
      hair: { style: 'messy', color: '#211b19' }, seed: 17
    })
    const shadow = Classic({
      name: 'The Caller', skin: '#11121a',
      top: { kind: 'hoodie', color: '#090b12' },
      pants: { kind: 'plain', color: '#05060a' },
      hair: { style: 'none' }, scale: 1.1, seed: 29
    })
    scene.add(hero.root, shadow.root)

    const phoneGlow = new T.PointLight('#83bfff', 9, 7)
    phoneGlow.position.set(200.8, 2.2, 2.6)
    scene.add(phoneGlow)

    return { hero, shadow, phoneGlow }
  },

  update(env) {
    const { state: S, index: k } = env
    const d = direct(env, [S.hero, S.shadow])

    // The articulated Classic rig contains intentional internal mesh contacts (shoulders/torso/hips).
    // Keep inter-character and floor checks active; skip only self-overlap checks for this rig.
    S.hero.allowSelf = true
    S.shadow.allowSelf = true

    // Room origin x=200. Keep the second character well outside Daniel's arm span.
    const heroPos = [200, 0, 2.5]
    const visitorPos = [200, 0, -5.5] // 8 studs apart.

    if (k === 0) {
      d.show(S.hero, ...heroPos, 180, 'worried')
      d.shot('wide', S.hero, { side: 18 })
      d.talk(S.hero)
    } else if (k === 1) {
      d.show(S.hero, ...heroPos, 180, 'worried')
      d.shot('medium', S.hero, { side: 24 })
      d.talk(S.hero)
    } else if (k === 2) {
      d.show(S.hero, ...heroPos, 180, 'scared')
      d.insert('phone')
      d.allowEmpty() // Intentional phone insert while Daniel narrates off-screen.
      d.talk(S.hero)
    } else if (k === 3) {
      d.show(S.hero, ...heroPos, 180, 'scared')
      d.show(S.shadow, ...visitorPos, 0, 'scared')
      d.closeUp(S.hero, { side: 16, tight: 1.15 })
      d.talk(S.hero)
    } else {
      // A two-character reveal with deliberately separated grounded positions.
      d.show(S.hero, 196, 0, 2.5, 180, 'shock')
      d.show(S.shadow, 204, 0, 2.5, 0, 'angry')
      d.shot('two', S.hero, { with: S.shadow, side: 13 })
      d.talk(S.hero)
    }

    S.phoneGlow.intensity = k === 2 ? 12 : 5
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
