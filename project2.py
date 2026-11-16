"""
Algoritma Analizi — Proje2
Veritabanı İndeksleme: B-tree, Red-Black Tree ve Radix Sort ile Bulk Loading

============================================================
STUDENT TEMPLATE — TODO ile işaretli bölümleri doldurun
============================================================

Öğrenci Adı:    Yunus Emre Coşkun
Öğrenci No:     2021221055

Talimatlar:
    1. Bu dosyada "TODO" araması yapın — doldurmanız gereken 5 bölüm var.
    2. TODO bölümleri DIŞINDAKİ hiçbir kodu değiştirmeyin.
    3. Hazır B-tree / sıralama kütüphaneleri KULLANMAYIN (sortedcontainers,
       BTrees, numpy.sort vb.). radix_sort içinde sorted() / list.sort()
       KULLANMAYIN. bisect modülünü kullanabilirsiniz.
    4. Sonuçları görmek için çalıştırın: python student_template.py
"""

import time
import math
import random
from bisect import bisect_left, bisect_right, insort

# matplotlib yüklü değilse grafik çizimi atlanır
try:
    import matplotlib
    matplotlib.use("Agg")  # Ekran gerektirmeyen backend
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except Exception:
    HAS_MATPLOTLIB = False
    print("UYARI: matplotlib yüklü değil. Grafikler atlanacak.")
    print("Kurulum: pip install matplotlib\n")


# ============================================================
# PART 0: B-tree Node (PROVIDED — DEĞİŞTİRMEYİN)
# ============================================================

class BTreeNode:
    """
    B-tree'nin bir node'u. Gerçek bir veritabanında her node diskte
    bir sayfaya (page / block) karşılık gelir; bir node'u okumak = 1 disk read.

    keys:      sıralı anahtar listesi
    children:  alt node listesi (leaf ise boş). Internal node'da
               len(children) == len(keys) + 1
    leaf:      True ise node bir leaf'tir

    Minimum degree t için (CLRS tanımı):
        root dışındaki her node:  t-1 ≤ len(keys) ≤ 2t-1
        root (boş değilse):        1  ≤ len(keys) ≤ 2t-1
        tüm leaf'ler aynı derinliktedir.
    """

    __slots__ = ("keys", "children", "leaf")

    def __init__(self, leaf=True):
        self.keys = []
        self.children = []
        self.leaf = leaf


# ============================================================
# PART 1: B-tree (TODO — search ve _split_child)
# ============================================================

class BTree:
    """
    Disk erişimlerini sayan bir B-tree (minimum degree t).

    Sayaçlar:
        disk_reads:  okunan node (page) sayısı
        disk_writes: yazılan node (page) sayısı
    """

    def __init__(self, t=2):
        if t < 2:
            raise ValueError("minimum degree t >= 2 olmalı")
        self.t = t
        self.root = BTreeNode(leaf=True)
        self.size = 0
        self.disk_reads = 0
        self.disk_writes = 0

    def search(self, key):
        """
        key'i ağaçta ara.

        Root'tan başlayarak her node'da key'in yerini bulun; eşitse
        bulundu, değilse uygun child'a inin. Ziyaret edilen HER node
        (root dahil) için self.disk_reads'i 1 artırın.

        Returns:
            (node, index) — key bulunursa (node.keys[index] == key)
            None          — key ağaçta yoksa
        """

        # ============================================================
        # TODO 1a: search metodunu implement edin (10 puan)
        #
        # Node içindeki arama için bisect_left kullanabilirsiniz
        # (veya kendi linear / binary search'ünüzü yazabilirsiniz —
        # raporda bu seçimin CPU maliyetine etkisini tartışacaksınız).
        # Leaf'e ulaşıp key'i bulamazsanız None döndürün.
        # Recursive veya iterative yazabilirsiniz.
        # ============================================================

        #benim yaptığım kısım başlangıcı
        suanki_dugum = self.root
        while True:
            self.disk_reads += 1

            bulunan_konum = bisect_left(suanki_dugum.keys, key)

            if bulunan_konum < len(suanki_dugum.keys) and suanki_dugum.keys[bulunan_konum] == key:
                return (suanki_dugum, bulunan_konum)

            if suanki_dugum.leaf:
                return None

            suanki_dugum = suanki_dugum.children[bulunan_konum]
        #benim yaptığım kısım bitişi

    def _split_child(self, x, i):
        """
        x'in i'nci child'ı y DOLU (2t-1 key) iken onu ikiye böl.

        Önce:   x.keys = [..., a, b, ...]           y = x.children[i]
                y.keys = [k0 ... k(t-2), k(t-1), kt ... k(2t-2)]

        Sonra:  medyan k(t-1) x'e çıkar (x.keys'te i pozisyonuna),
                y  = [k0 ... k(t-2)]        (t-1 key, ilk t child)
                z  = [kt ... k(2t-2)]       (t-1 key, son t child)
                z, x.children'da i+1 pozisyonuna eklenir.

        Ön koşul: x dolu değildir (proactive splitting bunu garanti eder).
        Bu işlem 3 node'u değiştirir: self.disk_writes += 3.
        """

        # ============================================================
        # TODO 1b: _split_child metodunu implement edin (10 puan)
        #
        # Yeni node'u BTreeNode(leaf=y.leaf) ile oluşturun.
        # y internal node ise child listesini de bölmeyi unutmayın
        # (y'nin 2t child'ının son t tanesi z'ye geçer).
        # Python list slicing (y.keys[t:]) işinizi kolaylaştırır.
        # Bölüm 3.2'deki şekli dikkatle inceleyin.
        # ============================================================

        #benim yaptığım kısım başlangıcı
        minimum_derece = self.t
        dolu_cocuk = x.children[i]
        yeni_sag_dugum = BTreeNode(leaf=dolu_cocuk.leaf)


        ortadaki_key = dolu_cocuk.keys[minimum_derece - 1]
        yeni_sag_dugum.keys = dolu_cocuk.keys[minimum_derece:]

        dolu_cocuk.keys = dolu_cocuk.keys[:minimum_derece - 1]

        if dolu_cocuk.leaf == False:
            yeni_sag_dugum.children = dolu_cocuk.children[minimum_derece:]
            dolu_cocuk.children = dolu_cocuk.children[:minimum_derece]

        x.keys.insert(i, ortadaki_key)
        x.children.insert(i + 1, yeni_sag_dugum)

        self.disk_writes += 3
        #benim yaptığım kısım bitişi

    # ---------------- PROVIDED — DEĞİŞTİRMEYİN ----------------

    def insert(self, key):
        """CLRS B-TREE-INSERT: proactive (yukarıdan aşağı) splitting ile ekleme."""
        r = self.root
        if len(r.keys) == 2 * self.t - 1:
            s = BTreeNode(leaf=False)
            s.children.append(r)
            self.root = s
            self._split_child(s, 0)
            self._insert_nonfull(s, key)
        else:
            self._insert_nonfull(r, key)
        self.size += 1

    def _insert_nonfull(self, x, key):
        """Dolu olmayan x node'unun alt ağacına key ekle (CLRS B-TREE-INSERT-NONFULL)."""
        while not x.leaf:
            i = bisect_right(x.keys, key)
            self.disk_reads += 1                       # child'ı diskten oku
            if len(x.children[i].keys) == 2 * self.t - 1:
                self._split_child(x, i)
                if key > x.keys[i]:
                    i += 1
            x = x.children[i]
        insort(x.keys, key)
        self.disk_writes += 1

    def height(self):
        """Root'tan leaf'e kenar sayısı (tek node'lu ağaç için 0)."""
        h, x = 0, self.root
        while not x.leaf:
            x = x.children[0]
            h += 1
        return h

    def stats(self):
        """(node sayısı, toplam key sayısı, fill factor) döndür."""
        nodes, keys = 0, 0
        stack = [self.root]
        while stack:
            x = stack.pop()
            nodes += 1
            keys += len(x.keys)
            stack.extend(x.children)
        fill = keys / (nodes * (2 * self.t - 1)) if nodes else 0.0
        return nodes, keys, fill


def check_btree(tree):
    """
    B-tree invariant'larını kontrol et (PROVIDED):
      - her node'da key'ler sıralı ve key sayısı [t-1, 2t-1] aralığında
        (root için [1, 2t-1], boş ağaç hariç)
      - internal node'da len(children) == len(keys) + 1
      - alt ağaçlardaki key'ler ayırıcı (separator) key'lere göre doğru tarafta
      - tüm leaf'ler aynı derinlikte
    """
    t = tree.t
    leaf_depths = set()

    def rec(x, lo, hi, depth, is_root):
        n = len(x.keys)
        if n > 2 * t - 1:
            return False
        if not is_root and n < t - 1:
            return False
        if is_root and n == 0 and not x.leaf:
            return False
        for a, b in zip(x.keys, x.keys[1:]):
            if a > b:
                return False
        for k in x.keys:
            if (lo is not None and k < lo) or (hi is not None and k > hi):
                return False
        if x.leaf:
            leaf_depths.add(depth)
            return len(x.children) == 0
        if len(x.children) != n + 1:
            return False
        bounds = [lo] + x.keys + [hi]
        return all(rec(c, bounds[j], bounds[j + 1], depth + 1, False)
                   for j, c in enumerate(x.children))

    ok = rec(tree.root, None, None, 0, True)
    return ok and len(leaf_depths) <= 1


# ============================================================
# PART 2: Red-Black Tree Baseline (PROVIDED — DEĞİŞTİRMEYİN)
# ============================================================

RED, BLACK = 0, 1


class RBNode:
    __slots__ = ("key", "color", "left", "right", "parent")

    def __init__(self, key, color=RED):
        self.key = key
        self.color = color
        self.left = self.right = self.parent = None


class RedBlackTree:
    """
    Klasik CLRS Red-Black Tree (sentinel NIL ile).
    Disk modelinde her node ayrı bir sayfadır: ziyaret edilen her node
    = 1 disk read (node_visits sayacı).
    """

    def __init__(self):
        self.NIL = RBNode(None, BLACK)
        self.NIL.left = self.NIL.right = self.NIL.parent = self.NIL
        self.root = self.NIL
        self.size = 0
        self.node_visits = 0

    def search(self, key):
        x = self.root
        while x is not self.NIL:
            self.node_visits += 1
            if key == x.key:
                return x
            x = x.left if key < x.key else x.right
        return None

    def _left_rotate(self, x):
        y = x.right
        x.right = y.left
        if y.left is not self.NIL:
            y.left.parent = x
        y.parent = x.parent
        if x.parent is self.NIL:
            self.root = y
        elif x is x.parent.left:
            x.parent.left = y
        else:
            x.parent.right = y
        y.left = x
        x.parent = y

    def _right_rotate(self, x):
        y = x.left
        x.left = y.right
        if y.right is not self.NIL:
            y.right.parent = x
        y.parent = x.parent
        if x.parent is self.NIL:
            self.root = y
        elif x is x.parent.right:
            x.parent.right = y
        else:
            x.parent.left = y
        y.right = x
        x.parent = y

    def insert(self, key):
        z = RBNode(key)
        z.left = z.right = self.NIL
        y, x = self.NIL, self.root
        while x is not self.NIL:
            y = x
            x = x.left if key < x.key else x.right
        z.parent = y
        if y is self.NIL:
            self.root = z
        elif key < y.key:
            y.left = z
        else:
            y.right = z
        self._insert_fixup(z)
        self.size += 1

    def _insert_fixup(self, z):
        while z.parent.color == RED:
            gp = z.parent.parent
            if z.parent is gp.left:
                y = gp.right
                if y.color == RED:                        # case 1
                    z.parent.color = BLACK
                    y.color = BLACK
                    gp.color = RED
                    z = gp
                else:
                    if z is z.parent.right:               # case 2
                        z = z.parent
                        self._left_rotate(z)
                    z.parent.color = BLACK                # case 3
                    z.parent.parent.color = RED
                    self._right_rotate(z.parent.parent)
            else:
                y = gp.left
                if y.color == RED:
                    z.parent.color = BLACK
                    y.color = BLACK
                    gp.color = RED
                    z = gp
                else:
                    if z is z.parent.left:
                        z = z.parent
                        self._right_rotate(z)
                    z.parent.color = BLACK
                    z.parent.parent.color = RED
                    self._left_rotate(z.parent.parent)
        self.root.color = BLACK

    def height(self):
        """Root'tan en derin node'a kenar sayısı."""
        if self.root is self.NIL:
            return -1
        best, stack = 0, [(self.root, 0)]
        while stack:
            x, d = stack.pop()
            best = max(best, d)
            for c in (x.left, x.right):
                if c is not self.NIL:
                    stack.append((c, d + 1))
        return best


# ============================================================
# PART 3: Linear-Time Sorting (TODO — counting sort ve radix sort)
# ============================================================

def counting_sort_by_digit(keys, shift, bits):
    """
    keys listesini, her anahtarın (key >> shift) & (2**bits - 1) "digit"ine
    göre STABLE olarak sırala (counting sort).

    Args:
        keys:  list[int] — negatif olmayan tamsayılar
        shift: digit'in başladığı bit pozisyonu (0, bits, 2*bits, ...)
        bits:  digit genişliği (bit). Base k = 2**bits.

    Returns:
        list[int] — yeni, digit'e göre stable sıralı liste.
                    O(n + k) sürede çalışmalı.
    """

    # ============================================================
    # TODO 2a: counting_sort_by_digit implement edin (10 puan)
    #
    # CLRS COUNTING-SORT'un üç adımını izleyin:
    #   1. Her digit değerinin kaç kez geçtiğini sayın (count dizisi, boyut k).
    #   2. Prefix sum ile her digit'in çıktıdaki son (veya ilk) pozisyonunu
    #      hesaplayın.
    #   3. Elemanları çıktı dizisine yerleştirin. STABILITY için
    #      yerleştirme yönüne dikkat edin (Bölüm 3.4).
    #
    # sorted(), list.sort() veya karşılaştırma tabanlı herhangi bir
    # sıralama KULLANMAYIN.
    # ============================================================

    #benim yaptığım kısım başlangıcı
    basamak_sayisi = 2 ** bits
    maske = basamak_sayisi - 1

    sayac_listesi = [0] * basamak_sayisi
    for sayi in keys:
        digit_degeri = (sayi >> shift) & maske
        sayac_listesi[digit_degeri] += 1

    toplam = 0
    for digit_degeri in range(basamak_sayisi):
        bu_digitten_kac_tane = sayac_listesi[digit_degeri]
        sayac_listesi[digit_degeri] = toplam
        toplam = toplam + bu_digitten_kac_tane

    sonuc_listesi = [0] * len(keys)
    for sayi in keys:
        digit_degeri = (sayi >> shift) & maske
        yerlesecegi_konum = sayac_listesi[digit_degeri]
        sonuc_listesi[yerlesecegi_konum] = sayi
        sayac_listesi[digit_degeri] += 1

    return sonuc_listesi
    #benim yaptığım kısım bitişi


def radix_sort(keys, bits=8, key_bits=32):
    """
    LSD radix sort: anahtarları en düşük anlamlı digit'ten başlayarak
    counting_sort_by_digit ile digit digit sırala.

    Args:
        keys:     list[int] — 0 ≤ key < 2**key_bits
        bits:     digit başına bit sayısı (base k = 2**bits)
        key_bits: anahtar genişliği (bit)

    Returns:
        list[int] — artan sırada sıralı yeni liste.
                    d = ceil(key_bits / bits) geçiş yapılır → O(d · (n + k)).
    """

    # ============================================================
    # TODO 2b: radix_sort implement edin (10 puan)
    #
    # shift = 0, bits, 2*bits, ... (key_bits'ten küçük olduğu sürece)
    # için counting_sort_by_digit'i çağırın. Her geçişin çıktısı bir
    # sonraki geçişin girdisidir. Boş liste için boş liste döndürün.
    # Girdi listesini değiştirmeyin (yeni liste döndürün).
    # ============================================================

    #benim yaptığım kısım başlangıcı
    siralanan_liste = keys.copy()

    if len(siralanan_liste) == 0:
        return siralanan_liste

    kaydirma_miktari = 0
    while kaydirma_miktari < key_bits:
        siralanan_liste = counting_sort_by_digit(siralanan_liste, kaydirma_miktari, bits)
        kaydirma_miktari = kaydirma_miktari + bits

    return siralanan_liste
    #benim yaptığım kısım bitişi


# ============================================================
# PART 4: Bulk Loading (PROVIDED — DEĞİŞTİRMEYİN)
# ============================================================

def bulk_load(sorted_keys, t):
    """
    SIRALI anahtarlardan B-tree'yi aşağıdan yukarıya (bottom-up) kur.

    Gerçek veritabanları CREATE INDEX sırasında tam olarak bunu yapar:
    önce veriyi sıralar, sonra leaf'leri soldan sağa TAM DOLU olarak
    doldurur ve üst seviyeleri ayırıcı key'lerden kurar. Hiç split yapılmaz.
    Her node tam bir kez yazılır.

    Ön koşul: sorted_keys artan sırada olmalı.
    """
    tree = BTree(t)
    n = len(sorted_keys)
    if n == 0:
        return tree
    max_keys = 2 * t - 1
    writes = 0

    # --- Seviye 0: leaf'ler (leaf, separator, leaf, separator, ...) ---
    nodes, seps = [], []
    i = 0
    while i < n:
        leaf = BTreeNode(leaf=True)
        leaf.keys = sorted_keys[i:i + max_keys]
        nodes.append(leaf)
        i += max_keys
        if i < n:
            seps.append(sorted_keys[i])
            i += 1
    if len(seps) == len(nodes):                 # son separator'ın sağı boş kaldı
        nodes.append(BTreeNode(leaf=True))
    if len(nodes) >= 2 and len(nodes[-1].keys) < t - 1:
        prev, last = nodes[-2], nodes[-1]       # son iki leaf'i dengele
        combined = prev.keys + [seps[-1]] + last.keys
        left = (len(combined) - 1) // 2
        prev.keys = combined[:left]
        seps[-1] = combined[left]
        last.keys = combined[left + 1:]
    writes += len(nodes)

    # --- Üst seviyeler ---
    while len(nodes) > 1:
        parents, psep = [], []
        j, m = 0, len(nodes)
        while j < m:
            cnt = min(2 * t, m - j)
            p = BTreeNode(leaf=False)
            p.children = nodes[j:j + cnt]
            p.keys = seps[j:j + cnt - 1]
            parents.append(p)
            j += cnt
            if j < m:
                psep.append(seps[j - 1])
        if len(parents) >= 2 and len(parents[-1].children) < t:
            prev, last = parents[-2], parents[-1]
            ch = prev.children + last.children
            ks = prev.keys + [psep[-1]] + last.keys
            cl = len(ch) // 2
            prev.children, last.children = ch[:cl], ch[cl:]
            prev.keys, psep[-1], last.keys = ks[:cl - 1], ks[cl - 1], ks[cl:]
        writes += len(parents)
        nodes, seps = parents, psep

    tree.root = nodes[0]
    tree.size = n
    tree.disk_writes = writes
    return tree


# ============================================================
# PART 5: Veri Setleri (PROVIDED — DEĞİŞTİRMEYİN)
# ============================================================

def generate_random_ids(n, seed=42):
    """Tekrarsız, rastgele 32-bit kayıt ID'leri (ör. UUID'nin bir parçası, hash)."""
    rng = random.Random(seed)
    return rng.sample(range(2 ** 32), n)


def generate_sequential_ids(n, start=1_000_000):
    """Artan (auto-increment) kayıt ID'leri — çoğu tablonun primary key'i böyledir."""
    return list(range(start, start + n))


def generate_queries(keys, n_queries=20000, hit_ratio=0.5, seed=7):
    """Yarısı mevcut, yarısı olmayan anahtarlardan oluşan sorgu seti."""
    rng = random.Random(seed)
    present = set(keys)
    hits = [rng.choice(keys) for _ in range(int(n_queries * hit_ratio))]
    misses = []
    while len(misses) < n_queries - len(hits):
        q = rng.randrange(2 ** 32)
        if q not in present:
            misses.append(q)
    qs = hits + misses
    rng.shuffle(qs)
    return qs


# ============================================================
# PART 6: Testler, Doğrulama ve Benchmark (PROVIDED — DEĞİŞTİRMEYİN)
# ============================================================

def _safe(fn):
    """Bir testi çalıştır; eksik/hatalı implementasyon exception fırlatırsa False say."""
    try:
        return bool(fn())
    except Exception:
        return False


def test_implementation():
    """Küçük, elle kurulmuş örnekler üzerinde birim testler."""
    print("  Testing B-tree and radix sort...")

    # Test 1: boş ağaçta arama
    bt = BTree(t=2)
    p1 = bt.search(5) is None
    print(f"    {'✓' if p1 else '✗'} Search in empty tree returns None")

    # Test 2: leaf split (t=2)
    def t2():
        bt = BTree(t=2)
        x = BTreeNode(leaf=False)
        y = BTreeNode(leaf=True); y.keys = [1, 2, 3]
        x.children = [y]
        bt._split_child(x, 0)
        return (x.keys == [2] and len(x.children) == 2
                and x.children[0].keys == [1] and x.children[1].keys == [3]
                and x.children[1].leaf and bt.disk_writes == 3)
    p2 = _safe(t2)
    print(f"    {'✓' if p2 else '✗'} _split_child on a full leaf (t=2)")

    # Test 3: internal node split (t=2), child'lar doğru bölünmeli
    def t3():
        bt = BTree(t=2)
        leaves = []
        for ks in ([1], [15], [25], [35]):
            lf = BTreeNode(leaf=True); lf.keys = ks; leaves.append(lf)
        y = BTreeNode(leaf=False); y.keys = [10, 20, 30]; y.children = leaves[:]
        other = BTreeNode(leaf=True); other.keys = [50]
        x = BTreeNode(leaf=False); x.keys = [40]; x.children = [y, other]
        bt._split_child(x, 0)
        return (x.keys == [20, 40] and len(x.children) == 3
                and x.children[0].keys == [10] and x.children[1].keys == [30]
                and x.children[0].children == leaves[:2]
                and x.children[1].children == leaves[2:]
                and x.children[2] is other and not x.children[1].leaf)
    p3 = _safe(t3)
    print(f"    {'✓' if p3 else '✗'} _split_child on a full internal node")

    # Test 4: rastgele ekleme + arama + invariant
    def t4():
        rng = random.Random(3)
        keys = rng.sample(range(100000), 2000)
        bt = BTree(t=3)
        for k in keys:
            bt.insert(k)
        found = all(bt.search(k) is not None and
                    bt.search(k)[0].keys[bt.search(k)[1]] == k for k in keys[:300])
        missing = all(bt.search(k) is None for k in range(100000, 100300))
        return check_btree(bt) and found and missing
    p4 = _safe(t4)
    print(f"    {'✓' if p4 else '✗'} 2000 random inserts: invariants hold, search correct")

    # Test 5: sıralı ekleme (t=2) + invariant
    def t5():
        bt = BTree(t=2)
        for k in range(1, 1001):
            bt.insert(k)
        return check_btree(bt) and all(bt.search(k) is not None for k in (1, 500, 1000))
    p5 = _safe(t5)
    print(f"    {'✓' if p5 else '✗'} 1000 sequential inserts (t=2): invariants hold")

    # Test 6: search disk read sayısı = yükseklik + 1 (leaf'teki key için)
    def t6():
        bt = BTree(t=2)
        for k in range(1, 1001):
            bt.insert(k)
        bt.disk_reads = 0
        x = bt.root
        while not x.leaf:
            x = x.children[0]
        return bt.search(x.keys[0]) is not None and bt.disk_reads == bt.height() + 1
    p6 = _safe(t6)
    print(f"    {'✓' if p6 else '✗'} Search reads exactly height+1 pages for a leaf key")

    # Test 7: counting sort stable mı?
    def t7():
        data = [0x12, 0x02, 0x11, 0x01, 0x22]
        return counting_sort_by_digit(data, 0, 4) == [0x11, 0x01, 0x12, 0x02, 0x22]
    p7 = _safe(t7)
    print(f"    {'✓' if p7 else '✗'} counting_sort_by_digit is stable")

    # Test 8: radix sort doğruluğu (farklı base'ler, tekrarlar, boş liste)
    def t8():
        rng = random.Random(11)
        data = [rng.randrange(2 ** 32) for _ in range(3000)] + [7, 7, 0, 2 ** 32 - 1]
        ok = all(radix_sort(data, bits=b) == sorted(data) for b in (1, 4, 8, 11, 16))
        return ok and radix_sort([], bits=8) == [] and data[-4:] == [7, 7, 0, 2 ** 32 - 1]
    p8 = _safe(t8)
    print(f"    {'✓' if p8 else '✗'} radix_sort matches sorted() for bits = 1, 4, 8, 11, 16")

    # Test 9: radix sort + bulk load geçerli bir B-tree üretir
    def t9():
        keys = generate_random_ids(5000, seed=5)
        srt = radix_sort(keys, bits=8)
        if srt is None or srt != sorted(keys):
            return False
        bt = bulk_load(srt, t=4)
        return check_btree(bt) and all(bt.search(k) is not None for k in keys[:300])
    p9 = _safe(t9)
    print(f"    {'✓' if p9 else '✗'} radix_sort + bulk_load builds a valid B-tree")

    all_passed = all([p1, p2, p3, p4, p5, p6, p7, p8, p9])
    if all_passed:
        print("    ✓ All tests passed!")
    else:
        print("    ✗ Some tests FAILED — fix your TODOs!")
    return all_passed


def build_btree_by_insert(keys, t):
    """Anahtarları teker teker ekleyerek B-tree kur; süreyi ölç.
    _split_child eksik/hatalıysa (exception) (None, süre) döndürür."""
    tree = BTree(t)
    start = time.perf_counter()
    try:
        for k in keys:
            tree.insert(k)
    except Exception:
        return None, time.perf_counter() - start
    return tree, time.perf_counter() - start


def build_btree_by_bulk_load(keys, t, bits=16):
    """Önce radix sort, sonra bulk load; iki aşamanın süresini ayrı ölç."""
    start = time.perf_counter()
    srt = radix_sort(keys, bits=bits)
    t_sort = time.perf_counter() - start
    if srt is None:
        return None, t_sort, 0.0
    start = time.perf_counter()
    tree = bulk_load(srt, t)
    t_load = time.perf_counter() - start
    return tree, t_sort, t_load


def measure_search(index, queries, truth):
    """Bir indekste tüm sorguları çalıştır; ortalama disk read ve doğruluğu döndür."""
    if isinstance(index, BTree):
        index.disk_reads = 0
        start = time.perf_counter()
        res = [index.search(q) is not None for q in queries]
        elapsed = time.perf_counter() - start
        reads = index.disk_reads
    else:
        index.node_visits = 0
        start = time.perf_counter()
        res = [index.search(q) is not None for q in queries]
        elapsed = time.perf_counter() - start
        reads = index.node_visits
    correct = res == [q in truth for q in queries]
    return {"avg_reads": reads / len(queries), "time": elapsed, "correct": correct}


def time_sort(fn, data, repeats=3):
    best = float("inf")
    out = None
    for _ in range(repeats):
        start = time.perf_counter()
        out = fn(data)
        best = min(best, time.perf_counter() - start)
    return best, out


# ============================================================
# PART 7: Görselleştirme (TODO — PLOT 4'Ü SİZ TAMAMLAYIN)
# ============================================================

def create_benchmark_plots(t_rows, rb_row, sort_rows, build_rows, base_rows, base_n):
    """
    2x2 benchmark figürünü oluştur.

    Args:
        t_rows:     list of dict {t, height, avg_reads, bound}   (B-tree, t taraması)
        rb_row:     dict {height, avg_reads}                     (Red-Black Tree)
        sort_rows:  list of dict {n, radix8, radix16, builtin}   (saniye)
        build_rows: list of dict {method, nodes, fill, writes, time}
        base_rows:  list of dict {bits, time}  — radix_sort süresi, digit genişliğine göre
        base_n:     base taramasında kullanılan eleman sayısı n
    """
    if not HAS_MATPLOTLIB:
        print("\n  Grafikler atlanıyor (matplotlib yok).")
        return

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    c_bt, c_rb, c_py, c_alt = "#e74c3c", "#3498db", "#7f8c8d", "#27ae60"

    # ----------------------------------------------------------
    # Plot 1: Arama başına disk read vs t (PROVIDED)
    # ----------------------------------------------------------
    ax = axes[0][0]
    if t_rows:
        ts = [r["t"] for r in t_rows]
        ax.plot(ts, [r["avg_reads"] for r in t_rows], "o-", color=c_bt,
                label="B-tree: avg disk reads / search")
        ax.plot(ts, [r["bound"] + 1 for r in t_rows], ":", color=c_bt, alpha=0.6,
                label="B-tree bound: log_t((n+1)/2) + 1")
        if rb_row:
            ax.axhline(rb_row["avg_reads"], color=c_rb, linestyle="--",
                       label=f"Red-Black Tree: {rb_row['avg_reads']:.1f}")
        ax.set_xscale("log", base=2)
    ax.set_xlabel("Minimum degree t (log scale)")
    ax.set_ylabel("Pages read per search")
    ax.set_title("Disk Reads per Search: B-tree vs Red-Black Tree")
    ax.legend(fontsize=9)
    ax.grid(True, which="both", alpha=0.3)

    # ----------------------------------------------------------
    # Plot 2: Sıralama süresi vs n, log-log (PROVIDED)
    # ----------------------------------------------------------
    ax = axes[0][1]
    if sort_rows:
        ns = [r["n"] for r in sort_rows]
        ax.loglog(ns, [r["radix8"] for r in sort_rows], "o-", color=c_bt,
                  label="radix_sort (bits=8, d=4)")
        ax.loglog(ns, [r["radix16"] for r in sort_rows], "s-", color=c_alt,
                  label="radix_sort (bits=16, d=2)")
        ax.loglog(ns, [r["builtin"] for r in sort_rows], "^--", color=c_py,
                  label="Python sorted() (Timsort, C)")
    ax.set_xlabel("Number of keys (n)")
    ax.set_ylabel("Time (s)")
    ax.set_title("Sorting 32-bit Keys (log-log)")
    ax.legend(fontsize=9)
    ax.grid(True, which="both", alpha=0.3)

    # ----------------------------------------------------------
    # Plot 3: Kurulum yöntemine göre fill factor (PROVIDED)
    # ----------------------------------------------------------
    ax = axes[1][0]
    if build_rows:
        xs = list(range(len(build_rows)))
        colors = [c_py, c_rb, c_bt][:len(build_rows)]
        bars = ax.bar(xs, [100 * r["fill"] for r in build_rows], color=colors)
        for b, r in zip(bars, build_rows):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(),
                    f"{r['nodes']} nodes\n{r['writes']} writes",
                    ha="center", va="bottom", fontsize=8)
        ax.set_xticks(xs)
        ax.set_xticklabels([r["method"] for r in build_rows])
        ax.set_ylim(0, 115)
    ax.set_ylabel("Fill factor (%)")
    ax.set_title("Node Utilization by Build Method")
    ax.grid(True, axis="y", alpha=0.3)

    # ----------------------------------------------------------
    # Plot 4: Radix sort digit genişliği trade-off (TODO)
    # ----------------------------------------------------------
    ax = axes[1][1]

    # ============================================================
    # TODO 3: Radix sort base trade-off grafiği (10 puan)
    #
    # x ekseni: digit genişliği b = base_rows[i]["bits"]
    # y ekseni: ölçülen süre    = base_rows[i]["time"]
    #
    # Ölçülen süreyi c_bt rengiyle çizin. Aynı eksende teorik maliyeti
    #     cost(b) = ceil(32 / b) * (base_n + 2**b)
    # kesikli çizgiyle çizin; iki eğriyi karşılaştırabilmek için teorik
    # eğriyi, b = 8 noktasında ölçülen süreye eşit olacak şekilde
    # ölçekleyin (scale = time(b=8) / cost(8)).
    # Eksenleri "Bits per digit (b)" ve "Time (s)" olarak etiketleyin,
    # y eksenini log ölçekte kullanın ve legend ekleyin. Başlık zaten ayarlı.
    # base_rows boşsa bu grafiği boş bırakın.
    # ============================================================

    #benim yaptığım kısım başlangıcı
    if len(base_rows) > 0:
        digit_genislikleri = []
        olculen_sureler = []
        for satir in base_rows:
            digit_genislikleri.append(satir["bits"])
            olculen_sureler.append(satir["time"])

        teorik_maliyetler = []
        for b in digit_genislikleri:
            teorik_maliyetler.append(math.ceil(32 / b) * (base_n + 2 ** b))

        b8_suresi = olculen_sureler[0]
        b8_maliyeti = teorik_maliyetler[0]
        for sira in range(len(digit_genislikleri)):
            if digit_genislikleri[sira] == 8:
                b8_suresi = olculen_sureler[sira]
                b8_maliyeti = teorik_maliyetler[sira]
        olcek = b8_suresi / b8_maliyeti

        olceklenmis_teorik = []
        for maliyet in teorik_maliyetler:
            olceklenmis_teorik.append(maliyet * olcek)

        en_iyi_b = digit_genislikleri[0]
        en_kisa_sure = olculen_sureler[0]
        for sira in range(len(olculen_sureler)):
            if olculen_sureler[sira] < en_kisa_sure:
                en_kisa_sure = olculen_sureler[sira]
                en_iyi_b = digit_genislikleri[sira]

        ax.plot(digit_genislikleri, olculen_sureler, "o-", color=c_bt,
                label="Measured radix_sort time")
        ax.plot(digit_genislikleri, olceklenmis_teorik, "--", color=c_py,
                label="Theory: ceil(32/b)*(n + 2^b), scaled at b=8")
        ax.axvline(en_iyi_b, color=c_alt, linestyle=":",
                   label="Best measured b = " + str(en_iyi_b))
        ax.set_yscale("log")
        ax.set_xticks(digit_genislikleri)
        ax.set_xlabel("Bits per digit (b)")
        ax.set_ylabel("Time (s)")
        ax.legend(fontsize=9)
    #benim yaptığım kısım bitişi

    ax.set_title(f"Radix Sort: Choosing the Base (n = {base_n})")
    ax.grid(True, which="both", alpha=0.3)

    plt.suptitle("Database Indexing: B-tree, Red-Black Tree & Radix Sort",
                 fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig("index_results.png", dpi=150, bbox_inches="tight")
    print("  Saved: index_results.png")
    plt.close()


# ============================================================
# PART 8: MAIN (PROVIDED — DEĞİŞTİRMEYİN)
# ============================================================

def main():
    print("=" * 60)
    print("Algoritma Analizi — Proje")
    print("Database Indexing: B-tree, Red-Black Tree & Radix Sort")
    print("=" * 60)

    # --- Adım 1: Birim testler ---
    print("\n[1] Testing implementation...")
    if not test_implementation():
        print("\n  [!] Tests failed. Fix your TODOs before trusting the results!\n")

    N = 100_000
    keys = generate_random_ids(N)
    truth = set(keys)
    queries = generate_queries(keys)

    # --- Adım 2: B-tree t taraması vs Red-Black Tree ---
    print(f"\n[2] Disk reads per search (n = {N}, {len(queries)} queries, 50% hits)...")
    rb = RedBlackTree()
    start = time.perf_counter()
    for k in keys:
        rb.insert(k)
    rb_build = time.perf_counter() - start
    m = measure_search(rb, queries, truth)
    rb_row = {"height": rb.height(), "avg_reads": m["avg_reads"]}
    print(f"  Red-Black Tree   : height={rb_row['height']:>3}  "
          f"avg reads={m['avg_reads']:6.2f}  build={rb_build:.2f}s  "
          f"correct={'✓' if m['correct'] else '✗'}  "
          f"(2·lg(n+1) = {2 * math.log2(N + 1):.1f})")
    t_rows = []
    for t in [2, 4, 8, 16, 64, 256]:
        bt, t_build = build_btree_by_insert(keys, t)
        if bt is None:
            print(f"  B-tree t={t:<4}    : insert failed — implement TODO 1b (_split_child)")
            continue
        m = measure_search(bt, queries, truth)
        bound = math.log((N + 1) / 2, t)
        t_rows.append({"t": t, "height": bt.height(), "avg_reads": m["avg_reads"],
                       "bound": bound})
        print(f"  B-tree t={t:<4}    : height={bt.height():>3}  "
              f"avg reads={m['avg_reads']:6.2f}  build={t_build:.2f}s  "
              f"correct={'✓' if m['correct'] and check_btree(bt) else '✗'}  "
              f"(log_t((n+1)/2) = {bound:.2f})")

    # --- Adım 3: Sıralama ölçeklenmesi ---
    print("\n[3] Sorting scaling (32-bit random keys)...")
    sort_rows = []
    for n in [50_000, 100_000, 200_000, 500_000, 1_000_000]:
        data = generate_random_ids(n, seed=n)
        t8, out8 = time_sort(lambda d: radix_sort(d, bits=8), data)
        t16, out16 = time_sort(lambda d: radix_sort(d, bits=16), data)
        tpy, ref = time_sort(sorted, data)
        ok = out8 == ref and out16 == ref
        sort_rows.append({"n": n, "radix8": t8, "radix16": t16, "builtin": tpy})
        print(f"  n={n:>7}: radix(b=8)={t8:.3f}s  radix(b=16)={t16:.3f}s  "
              f"sorted()={tpy:.4f}s  correct={'✓' if ok else '✗'}")
        print(f"             T_radix8/n={t8 / n:.2e}  T_radix16/n={t16 / n:.2e}  "
              f"T_sorted/(n·lg n)={tpy / (n * math.log2(n)):.2e}")

    # --- Adım 4: Base (digit genişliği) taraması ---
    base_n = 100_000
    print(f"\n[4] Radix sort base sweep (n = {base_n})...")
    data = generate_random_ids(base_n, seed=99)
    base_rows = []
    for b in [1, 2, 4, 8, 11, 16, 20]:
        tb, out = time_sort(lambda d: radix_sort(d, bits=b), data)
        if out is None:
            continue
        base_rows.append({"bits": b, "time": tb})
        d = math.ceil(32 / b)
        print(f"  b={b:>2} (k=2^{b:<2}, d={d:>2}): {tb:.3f}s   "
              f"model d·(n+k) = {d * (base_n + 2 ** b):>10,}")

    # --- Adım 5: Index kurulum yöntemleri ---
    T_BUILD = 64
    print(f"\n[5] Building an index of n = {N} keys (t = {T_BUILD})...")
    build_rows = []
    for label, ks in [("insert (random)", keys),
                      ("insert (sequential)", generate_sequential_ids(N))]:
        bt, tb = build_btree_by_insert(ks, T_BUILD)
        if bt is None:
            print(f"  {label:<22}: insert failed — implement TODO 1b (_split_child)")
            continue
        nodes, _, fill = bt.stats()
        build_rows.append({"method": label, "nodes": nodes, "fill": fill,
                           "writes": bt.disk_writes, "time": tb})
        print(f"  {label:<22}: nodes={nodes:>6}  fill={100 * fill:5.1f}%  "
              f"writes={bt.disk_writes:>7}  height={bt.height()}  time={tb:.2f}s")
    bt, t_sort, t_load = build_btree_by_bulk_load(keys, T_BUILD)
    if bt is not None:
        nodes, _, fill = bt.stats()
        build_rows.append({"method": "radix sort + bulk load", "nodes": nodes,
                           "fill": fill, "writes": bt.disk_writes,
                           "time": t_sort + t_load})
        print(f"  {'radix sort + bulk load':<22}: nodes={nodes:>6}  fill={100 * fill:5.1f}%  "
              f"writes={bt.disk_writes:>7}  height={bt.height()}  "
              f"time={t_sort:.2f}s sort + {t_load:.2f}s load  "
              f"valid={'✓' if check_btree(bt) else '✗'}")

    # --- Adım 6: Grafikler ---
    print("\n[6] Generating plots...")
    create_benchmark_plots(t_rows, rb_row, sort_rows, build_rows, base_rows, base_n)

    # --- Adım 7: Özet ---
    print("\n[7] Summary...")
    print("  " + "=" * 60)
    print(f"  {'Index':<16} | {'Height':>6} | {'Reads/search':>12}")
    print("  " + "-" * 40)
    print(f"  {'Red-Black Tree':<16} | {rb_row['height']:>6} | {rb_row['avg_reads']:>12.2f}")
    for r in t_rows:
        print(f"  {'B-tree t=' + str(r['t']):<16} | {r['height']:>6} | {r['avg_reads']:>12.2f}")
    print(f"\n  {'n':>8} | {'radix b=8':>10} | {'radix b=16':>10} | {'sorted()':>9}")
    print("  " + "-" * 46)
    for r in sort_rows:
        print(f"  {r['n']:>8} | {r['radix8']:>10.3f} | {r['radix16']:>10.3f} | "
              f"{r['builtin']:>9.4f}")
    print("  " + "=" * 60)

    print("\n" + "=" * 60)
    print("Experiment complete! Check index_results.png for plots.")
    print("Use these results for your project report.")
    print("=" * 60)


if __name__ == "__main__":
    main()
