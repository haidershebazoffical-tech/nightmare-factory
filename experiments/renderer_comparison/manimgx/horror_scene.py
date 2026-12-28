import manimgx as m

# Match the portrait benchmark canvas used by the other renderer.
m.config.pixel_width, m.config.pixel_height = 720, 1280
m.config.frame_rate = 30

class HorrorCorridor(m.Scene):
    def construct(self):
        bg = m.Rectangle(width=8.0, height=14.22, color="#08090d", fill_opacity=1)
        corridor = m.Polygon(
            [-3.8, -7.1, 0], [3.8, -7.1, 0], [1.65, 6.8, 0], [-1.65, 6.8, 0],
            color="#25242a", fill_opacity=1
        )
        door = m.Rectangle(width=3.0, height=5.6, color="#4b3023", fill_opacity=1)
        door.move_to([0, 0.6, 0])
        handle = m.Circle(radius=0.12, color="#c6a15c", fill_opacity=1)
        handle.move_to([1.05, 0.45, 0])
        light = m.Ellipse(width=1.5, height=0.32, color="#d7d1b8", fill_opacity=0.85)
        light.move_to([0, 6.3, 0])
        shadow = m.Ellipse(width=2.3, height=0.3, color="#000000", fill_opacity=0)
        shadow.move_to([0, -4.7, 0])
        phone = m.RoundedRectangle(width=1.05, height=2.0, corner_radius=0.16, color="#30343d", fill_opacity=1)
        phone.move_to([2.75, -5.25, 0])
        screen = m.Rectangle(width=0.84, height=1.68, color="#14202c", fill_opacity=0)
        screen.move_to(phone.get_center())
        caption = m.Text("SOMEONE IS INSIDE.", font_size=48, color="#ffffff")
        caption.move_to([0, -6.45, 0])
        self.add(bg, corridor, door, handle, light, shadow, phone, screen, caption)
        self.play(door.animate.shift([-0.16, 0, 0]), run_time=1.6, rate_func=m.smooth)
        self.play(light.animate.set_opacity(0.08), run_time=0.08)
        self.play(light.animate.set_opacity(0.85), run_time=0.08)
        self.play(shadow.animate.set_opacity(0.85).scale(1.3), run_time=0.45, rate_func=m.ease_in_quad)
        self.play(screen.animate.set_opacity(1), run_time=0.18)
        self.play(handle.animate.rotate(0.22), run_time=0.35, rate_func=m.smooth)
        self.wait(2.26)
