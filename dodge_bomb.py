import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


 #Issue1
""" 
オブジェクトが画面内か画面外かを縦横それぞれ判定し，真理値タプル（横方向，縦方向）を返す
引数：obj_rct（こうかとんRectまたは爆弾Rect）
戻り値：画面内ならTrue，画面外ならFalseのタプル (yoko, tate)
"""
def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom: 
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None: #演習1
    """
    ゲームオーバー時に半透明の黒画面と「Game Over」・泣き顔こうかとんを5秒間表示する
    """
    black_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(black_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    black_img.set_alpha(200)
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH/2, HEIGHT/2))
    black_img.blit(txt, txt_rct)
    kk_cry_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    kk_cry_rct1 = kk_cry_img.get_rect(center=(WIDTH/2 - 200, HEIGHT/2))
    kk_cry_rct2 = kk_cry_img.get_rect(center=(WIDTH/2 + 200, HEIGHT/2))
    black_img.blit(kk_cry_img, kk_cry_rct1)
    black_img.blit(kk_cry_img, kk_cry_rct2)
    screen.blit(black_img, [0, 0])
    pg.display.update()
    time.sleep(5)    

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:  #演習2
    """
    10段階の大きさを変えた爆弾Surfaceのリストと加速度のリストを生成する
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]: #演習3
    """
    移動量タプルと対応するこうかとん画像Surfaceの辞書を返す
    """
    kk_img = pg.image.load("fig/3.png")
    kk_img_r = pg.transform.flip(kk_img, True, False)
    kk_dict = {
        (0, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5, 0): pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5, +5): pg.transform.rotozoom(kk_img, 45, 0.9),
        (0, +5): pg.transform.rotozoom(kk_img_r, -90, 0.9),
        (+5, +5): pg.transform.rotozoom(kk_img_r, -45, 0.9),
        (+5, 0): pg.transform.rotozoom(kk_img_r, 0, 0.9),
        (+5, -5): pg.transform.rotozoom(kk_img_r, 45, 0.9),
        (0, -5): pg.transform.rotozoom(kk_img_r, 90, 0.9),
        (-5, -5): pg.transform.rotozoom(kk_img, -45, 0.9),
    }
    return kk_dict


def calc_orientation( #演習4
    org: pg.Rect,
    dst: pg.Rect,
    current_xy: tuple[float, float]
) -> tuple[float, float]:
    """
    orgから見てdstがある方向ベクトル（ノルム√50）を返す
    距離が300未満の場合は慣性としてcurrent_xyをそのまま返す
    引数：org（爆弾Rect），dst（こうかとんRect），current_xy（現在の移動方向ベクトル）
    戻り値：正規化後の方向ベクトル（vx, vy）またはcurrent_xy
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    norm = math.sqrt(dx**2 + dy**2)
    if norm < 300:
        return current_xy
    vx = dx / norm * math.sqrt(50)
    vy = dy / norm * math.sqrt(50)
    return vx, vy



def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_img = pg.Surface((20, 20))
    pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10)
    bb_imgs, bb_accs = init_bb_imgs()
    bb_rct = bb_imgs[0].get_rect()
    bb_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    vx, vy = +5, +5

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
        if kk_rct.colliderect(bb_rct):
            gameover(screen) #演習1
            return
        screen.blit(bg_img, [0, 0])

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, tpl in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += tpl[0]
                sum_mv[1] += tpl[1]
        kk_img = kk_imgs[tuple(sum_mv)]        
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        screen.blit(kk_img, kk_rct)

        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        avx = vx * bb_accs[min(tmr//500, 9)]
        avy = vy * bb_accs[min(tmr//500, 9)]
        bb_img = bb_imgs[min(tmr//500, 9)]
        bb_rct.width = bb_img.get_rect().width
        bb_rct.height = bb_img.get_rect().height
        bb_rct.move_ip(avx, avy)
        yoko, tate = check_bound(bb_rct)
        if not yoko:
            vx *= -1
        if not tate:
            vy *= -1
        screen.blit(bb_img, bb_rct)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()