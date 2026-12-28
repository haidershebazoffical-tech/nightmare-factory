import manimgx as m

class HorrorCorridor(m.Scene):
    def construct(self):
        bg = m.Rectangle(width=14.0, height=24.0, color="#08090d", fill_opacity=1)
        corridor = m.Polygon(
            [-3.6, -12, 0], [3.6, -12, 0], [1.7, 7, 0], [-1.7, 7, 0],
            color="#25242a", fill_opacity=1
        )
        door = m.Rectangle(width=4.2, height=10.0, color="#4b3023", fill_opacity=1)
        door.move_to([0, 1.0, 0])
        handle = m.Circle(radius=0.16, color="#c6a15c", fill_opacity=1)
        handle.move_to([1.45, 0.6, 0])
        light = m.Ellipse(width=2.0, height=0.42, color="#d7d1b8", fill_opacity=0.85)
        light.move_to([0, 10.1, 0])
        shadow = m.Ellipse(width=3.0, height=0.35, color="#000000", fill_opacity=0)
        shadow.move_to([0, -7.5, 0])
        phone = m.RoundedRectangle(width=1.65, height=3.1, corner_radius=0.2, color="#30343d", fill_opacity=1)
        phone.move_to([4.1, -8.7, 0])
        screen = m.Rectangle(width=1.35, height=2.65, color="#14202c", fill_opacity=0)
        screen.move_to(phone.get_center())
        caption = m.Text("SOMEONE IS INSIDE.", font_size=26, color="#ffffff")
        caption.move_to([0, -10.8, 0])
        self.add(bg, corridor, door, handle, light, shadow, phone, screen, caption)
        self.play(door.animate.shift([-0.18, 0, 0]), run_time=1.6, rate_func=m.smooth)
        self.play(light.animate.set_opacity(0.08), run_time=0.08)
        self.play(light.animate.set_opacity(0.85), run_time=0.08)
        self.play(shadow.animate.set_opacity(0.85).scale(1.3), run_time=0.45, rate_func=m.ease_in_quad)
        self.play(screen.animate.set_opacity(1), run_time=0.18)
        self.play(handle.animate.rotate(0.22), run_time=0.35, rate_func=m.smooth)
        self.wait(1.26)
