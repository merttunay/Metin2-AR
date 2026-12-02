
extends Node3D


# ==============================
# BAGLANTILAR
# ==============================

var udp = PacketPeerUDP.new()

var video_server = TCPServer.new()

var video_client: StreamPeerTCP

var video_buffer = PackedByteArray()


# ==============================
# KAMERA GORUNTUSU
# ==============================

var kamera_paneli: TextureRect

var kamera_texture: ImageTexture


# ==============================
# 3D NESNELER
# ==============================

@onready var kilic = $ZehirKilici

@onready var kamera = $Camera3D


# ==============================
# TAKIP AYARLARI
# ==============================

var hedef_konum = Vector3.ZERO

var son_veri = 0

var hedef_boyut = 1.0

var boyut_carpani = 10.0

var el_aktif = false


# ==============================
# BASLANGIC
# ==============================

func _ready():

	if udp.bind(5005, "127.0.0.1") != OK:

		print("UDP baglanti hatasi")

		set_process(false)

		return


	if video_server.listen(5006, "127.0.0.1") != OK:

		print("TCP baglanti hatasi")

		set_process(false)

		return


	kilic.visible = false


	# Kamera arka plan katmani

	var katman = CanvasLayer.new()

	katman.layer = -1

	add_child(katman)


	kamera_paneli = TextureRect.new()

	katman.add_child(kamera_paneli)


	kamera_paneli.expand_mode = TextureRect.EXPAND_IGNORE_SIZE

	kamera_paneli.stretch_mode = TextureRect.STRETCH_SCALE

	kamera_paneli.set_anchors_and_offsets_preset(
		Control.PRESET_FULL_RECT
	)


	# 3D sahne ortami

	var ortam = WorldEnvironment.new()

	var ayar = Environment.new()


	ayar.background_mode = Environment.BG_CANVAS

	ayar.background_canvas_max_layer = -1


	# Aydinlatma

	ayar.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR

	ayar.ambient_light_color = Color.WHITE

	ayar.ambient_light_energy = 0.5


	ortam.environment = ayar

	add_child(ortam)


	print("Python baglantisi bekleniyor...")


# ==============================
# ANA DONGU
# ==============================

func _process(delta):

	video_al()

	el_takibi(delta)


# ==============================
# KAMERA VERISINI AL
# ==============================

func video_al():

	if video_client == null:

		if video_server.is_connection_available():

			video_client = video_server.take_connection()

			video_buffer.clear()

		else:

			return


	video_client.poll()


	if video_client.get_status() != StreamPeerTCP.STATUS_CONNECTED:

		video_client = null

		video_buffer.clear()

		return


	var miktar = video_client.get_available_bytes()


	if miktar > 0:

		var sonuc = video_client.get_data(miktar)

		if sonuc[0] == OK:

			video_buffer.append_array(sonuc[1])


	while video_buffer.size() >= 4:

		var boyut = video_buffer.decode_u32(0)


		if boyut == 0 or boyut > 5000000:

			video_client.disconnect_from_host()

			video_client = null

			video_buffer.clear()

			return


		if video_buffer.size() < boyut + 4:

			break


		var jpg = video_buffer.slice(4, boyut + 4)

		video_buffer = video_buffer.slice(boyut + 4)


		var resim = Image.new()


		if resim.load_jpg_from_buffer(jpg) == OK:

			if kamera_texture == null:

				kamera_texture = ImageTexture.create_from_image(resim)

				kamera_paneli.texture = kamera_texture


			elif kamera_texture.get_size() != Vector2(resim.get_size()):

				kamera_texture.set_image(resim)


			else:

				kamera_texture.update(resim)


# ==============================
# EL VE KILIC TAKIBI
# ==============================

func el_takibi(delta):

	while udp.get_available_packet_count() > 0:

		var paket = udp.get_packet()

		var mesaj = paket.get_string_from_utf8()

		var veri = JSON.parse_string(mesaj)


		if not veri is Dictionary:

			continue


		el_aktif = veri.get("aktif", false)


		if not el_aktif:

			kilic.visible = false

			continue


		if not veri.has("x") or not veri.has("y"):

			continue


		var boyut = get_viewport().get_visible_rect().size


		var ekran_konumu = Vector2(

			float(veri["x"]) * boyut.x,

			float(veri["y"]) * boyut.y

		)


		# Elin 3D sahnedeki konumu

		hedef_konum = kamera.project_position(

			ekran_konumu,

			3.0

		)


		# Dinamik kilic boyutu

		if veri.has("boyut"):

			hedef_boyut = clampf(

				float(veri["boyut"]) * boyut_carpani,

				0.3,

				2.0

			)


		son_veri = Time.get_ticks_msec()


		if not kilic.visible:

			kilic.global_position = hedef_konum

			kilic.scale = Vector3.ONE * hedef_boyut


		kilic.visible = true


	# Baglanti zaman asimi

	if Time.get_ticks_msec() - son_veri > 300:

		el_aktif = false

		kilic.visible = false


	if not el_aktif:

		return


	# Hareket yumusatma

	var yumusatma = 1.0 - exp(-15.0 * delta)


	kilic.global_position = kilic.global_position.lerp(

		hedef_konum,

		yumusatma

	)


	kilic.scale = kilic.scale.lerp(

		Vector3.ONE * hedef_boyut,

		yumusatma

	)


# ==============================
# BAGLANTILARI KAPAT
# ==============================

func _exit_tree():

	udp.close()

	if video_client != null:

		video_client.disconnect_from_host()

	video_server.stop()
