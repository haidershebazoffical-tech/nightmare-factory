// Stateless bedroom horror scene with camera-safe blocking and clear floor space.
import { setThree, T, Classic, indoor, grade, renderShot, loadFonts, direct, captions } from '../lib/blocky/index.js'

export default {
  async create({ THREE, scene }) {
    setThree(THREE)
    await loadFonts()

    // Bedroom bounds: x ±12, z ±10 around world origin [200,0,0].
    // Stage actors in the open front half, away from the bed, nightstand and wardrobe.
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
    phoneGlow.position.set(199.2, 2.2, 6.4)
    scene.add(phoneGlow)
    return { hero, shadow, phoneGlow }
  },

  update(env) {
    const { state: S, index: k } = env
    const d = direct(env, [S.hero, S.shadow])

    // The avatar rig has designed internal limb/torso contacts; retain all other QA.
    S.hero.allowSelf = true
    S.shadow.allowSelf = true

    // Clear floor area in front of the furniture; maintain generous actor separation.
    const heroPos = [197.5, 0, 5.5]
    const callerPos = [202.5, 0, 5.5]

    if (k === 0) {
      d.show(S.hero, ...heroPos, 180, 'worried')
      d.shot('wide', S.hero, { side: 18 })
      d.talk(S.hero)
    } else if (k === 1) {
      d.show(S.hero, ...heroPos, 180, 'worried')
      d.shot('medium', S.hero, { side: 20 })
      d.talk(S.hero)
    } else if (k === 2) {
      d.show(S.hero, ...heroPos, 180, 'scared')
      d.shot('medium', S.hero, { side: 20 })
      d.talk(S.hero)
    } else if (k === 3) {
      d.show(S.hero, ...heroPos, 180, 'scared')
      d.shot('medium', S.hero, { side: 18 })
      d.talk(S.hero)
    } else {
      d.show(S.hero, ...heroPos, 180, 'shock')
      d.show(S.shadow, ...callerPos, 0, 'angry')
      d.shot('wide', S.hero, { side: 22 })
      d.allowEmpty()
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
