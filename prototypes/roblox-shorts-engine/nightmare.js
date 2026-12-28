// 30-second vertical Roblox-like horror scene. Stateless blocking on every frame.
import { setThree, T, Classic, indoor, grade, renderShot, loadFonts, direct, captions } from '../lib/blocky/index.js'

export default {
  async create({ THREE, scene }) {
    setThree(THREE)
    await loadFonts()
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
    S.hero.allowSelf = true
    S.shadow.allowSelf = true

    const heroX = [197.5,197.5,197.5,197.5,197.5,196.8,196.8,196.8][k] ?? 197.5
    const heroZ = [5.5,5.5,5.5,4.8,4.8,4.8,4.8,4.8][k] ?? 5.5
    const callerX = [203.5,203.5,203.5,203.5,203.5,203.5,202.5,202.5][k] ?? 203.5
    const callerZ = [0.5,0.5,0.5,0.5,0.5,0.5,1.5,1.5][k] ?? 0.5
    const faces = ['worried','worried','scared','scared','shock','scared','scared','shock']
    const shots = ['wide','medium','ots','low','face','medium','wide','two']

    d.show(S.hero, heroX, 0, heroZ, 180, faces[k] ?? 'scared')
    if (k >= 5) d.show(S.shadow, callerX, 0, callerZ, 0, 'angry')

    if (k === 0) d.shot('wide', S.hero, { side: 20 })
    else if (k === 1) d.shot('medium', S.hero, { side: 18 })
    else if (k === 2) d.shot('medium', S.hero, { side: 16 })
    else if (k === 3) d.shot('low', S.hero, { side: 18 })
    else if (k === 4) d.shot('face', S.hero, { side: 14 })
    else if (k === 5) d.shot('medium', S.hero, { side: 18 })
    else if (k === 6) d.shot('wide', S.hero, { side: 20 })
    else d.shot('two', S.hero, { with: S.shadow, side: 18 })

    if (k === 7) d.allowEmpty()
    d.talk(S.hero)
    S.phoneGlow.intensity = k < 2 ? 12 : (k > 5 ? 2 : 6)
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
