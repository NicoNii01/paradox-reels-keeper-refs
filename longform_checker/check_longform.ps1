<#
  check_longform.ps1  -  Paradox Reels long-form .bin checker (S1 - S21)

  What it does
    Looks through a folder (and all sub folders) for the long-form .bin parts
    and tells you exactly which parts are MISSING, which have the WRONG SIZE
    (broken / half downloaded), and which are browser duplicates such as
    "name (1).bin". Nothing is changed, moved or deleted.

  How to run
    Double-click CHECK_LONGFORM_WINDOWS.bat  (same folder as this file)
    or:  powershell -ExecutionPolicy Bypass -File check_longform.ps1 -Folder "D:\Paradox Reels"

  Options
    -Folder <path>   Where to look (default: the folder this script is in)
    -Deep            Also check every file's SHA-256 (slow, but finds corrupt
                     files that have the right size). Needs about 4 GB of reading.
    -Series 6,9,12   Only check these series (default: all 1-21)
    -NoPause         Do not wait for a key press at the end

  Output
    LONGFORM_CHECK_REPORT.txt   full report (saved in -Folder)
    MISSING_LONGFORM_LIST.txt   only the files to download again
#>
param(
  [string]$Folder = $PSScriptRoot,
  [switch]$Deep,
  [int[]]$Series,
  [switch]$NoPause
)

$ErrorActionPreference = 'Stop'
if (-not $Folder) { $Folder = (Get-Location).Path }
if (-not (Test-Path -LiteralPath $Folder)) { Write-Host "Folder not found: $Folder" -ForegroundColor Red; if (-not $NoPause) { pause }; exit 1 }
$Folder = (Resolve-Path -LiteralPath $Folder).Path

# series,name,size,sha256
$manifestText = @'
1,S1_Rewind_LONGFORM_1080p_part00.bin,29360128,2d0b9867b8167365989042c4053ae3090e3c7a4559900ba528cf685c03368678
1,S1_Rewind_LONGFORM_1080p_part01.bin,29360128,e88ae64673f583aa4b72854deeaf501fcd5eb27dd5593efd849022f4b62af328
1,S1_Rewind_LONGFORM_1080p_part02.bin,29360128,7f083847cc7aa313f6949bac4c87100ebe8aa18eba5b573ea8e83e9079366f83
1,S1_Rewind_LONGFORM_1080p_part03.bin,29360128,fa80558c337fd35281cf5930473681492e67b761d5d9d705ad69370347ae810e
1,S1_Rewind_LONGFORM_1080p_part04.bin,29360128,4747221d7f7c78548fc4b856e854c022761edf65f969877b13b6122a5cc1a607
1,S1_Rewind_LONGFORM_1080p_part05.bin,29360128,ce858d1e9ed62e5c0bf1b60eeac2cea434d39e94f875aae7e0f544dc161e0054
1,S1_Rewind_LONGFORM_1080p_part06.bin,10894017,5e1305a37a47fb7735a98e418485aec2130363ff43e0fb42aadb52894c00d2ba
2,S2_Fortnite_LONGFORM_1080p_part00.bin,29360128,502cb090aa84204fb355414e7ea59fe0dbf6878babe599417e9ab961259afda4
2,S2_Fortnite_LONGFORM_1080p_part01.bin,29360128,1d4e8d8d44c2e6060daebcb4ebe4011e644eca46af143dfa2d38fed18008aecd
2,S2_Fortnite_LONGFORM_1080p_part02.bin,29360128,b9ac55221682828d2681894be1467b5835142337661ad2054956b905263d47dc
2,S2_Fortnite_LONGFORM_1080p_part03.bin,29360128,1620be1a3ec000d60ef27ef5cc533f5fc1949c2c12aabf5036b5893dc1d8a6d9
2,S2_Fortnite_LONGFORM_1080p_part04.bin,29360128,5c92f02966968cf3d6475cfe4cfb8eb34c12ea8c89e85edadc38eaf8150f6c17
2,S2_Fortnite_LONGFORM_1080p_part05.bin,26670574,76eff2c72e798ae7373db43454c8ebcbb1d6812b0d694fc61982bb237762109d
3,S3_LoL_LONGFORM_1080p_part00.bin,29360128,d130ad65ece75565bf37f19ee978fed4d84c94aafe982eedbdd10056ac22f51b
3,S3_LoL_LONGFORM_1080p_part01.bin,29360128,12457231706aa6608a9b72adde80bcdbec3d2b3b64d1b628ed07397566276ae5
3,S3_LoL_LONGFORM_1080p_part02.bin,29360128,8aa6c66f13925b000fc83e27cd9d620fbf52945a658e327bcbde18ad147c08aa
3,S3_LoL_LONGFORM_1080p_part03.bin,29360128,741ea1f2ce843b6deb3b26227cc480ceb94701a630dec0cad318c71d2e440f08
3,S3_LoL_LONGFORM_1080p_part04.bin,29360128,edc25d17c5bd93988f9d0cd212ec177fb73c107592224c026594aa948dbad5d7
3,S3_LoL_LONGFORM_1080p_part05.bin,29360128,13d0564e7bf031c8b71e3f7825755598bc305349acd02d810f9c32f9cc7b1473
3,S3_LoL_LONGFORM_1080p_part06.bin,10239208,27b3949afa495d088259a6aec7e77173e0b6adcb3c9b0fa5d370a690795c6e2b
4,S4_Stocks_LONGFORM_1080p_part00.bin,29360128,9a530f3c3687abc9d7af07893d960f2286e516888adfb8336032547c19108ed7
4,S4_Stocks_LONGFORM_1080p_part01.bin,29360128,a096c254fdded7bd645c41ac02d029db611061bd70a7819fae9a3c724bb5fc8a
4,S4_Stocks_LONGFORM_1080p_part02.bin,29360128,93cd3c62559729f105c2ba4ce847fbe260d1758fce984789fa99b0190b38b9d8
4,S4_Stocks_LONGFORM_1080p_part03.bin,29360128,7f6575de395ca949a458dc40569ff2ae8f2de496b96a6c7ac6604a43b57ba497
4,S4_Stocks_LONGFORM_1080p_part04.bin,29360128,913b026c370c725a2e303e56cedfd9cb3458650cf07a7f247fef6d0fd23b4f17
4,S4_Stocks_LONGFORM_1080p_part05.bin,29360128,452b7dacb4b28ebc4f9fafe80613df6344e51d33408522dd13db01e302bc6f01
4,S4_Stocks_LONGFORM_1080p_part06.bin,26746925,704467fe261810cf2dd642b4fe1226e3377fee5c7fcca01b521eee7424de8e0f
5,S5_Crypto_LONGFORM_1080p_part00.bin,29360128,741f88d4ebb4f2ffe1c8293194a3a23d8b7bbbf0089958758a34062cbf3540ad
5,S5_Crypto_LONGFORM_1080p_part01.bin,29360128,d9c2df3f5b05ec9754e860bf9586b875d8e2609d6d55afed42095b9d7ebd19ba
5,S5_Crypto_LONGFORM_1080p_part02.bin,29360128,edc7ac7bb3b70a1d7c5a01f30c9a5d22719ca95a15fc766f07ad45c960bdfbe0
5,S5_Crypto_LONGFORM_1080p_part03.bin,29360128,94af932c99e602672415ec34b12c7a289ea0e2981e9ada138f7ec8762c531034
5,S5_Crypto_LONGFORM_1080p_part04.bin,29360128,dc66ddad1ea31b61b77abe7104a1d668f12d6f4414e041f5850f1b1f3ade76e0
5,S5_Crypto_LONGFORM_1080p_part05.bin,29360128,1c6ad52469a3b01abfc8751b1aba7ca27b545c008dc098c3d5d5fe392417d9af
5,S5_Crypto_LONGFORM_1080p_part06.bin,20563330,3b4070d3335a28fa24e77d8ce0e2d8016e1f95a1914bf0fc887f942bd42493fc
6,S6_Minecraft_LONGFORM_1080p_part00.bin,29360128,464801b5452e51fffb4d35237927eb9ef9e2c1286cb6b61d636ace2e2d9c25bb
6,S6_Minecraft_LONGFORM_1080p_part01.bin,29360128,cc002ea88d1fd75033e9b7c4020ee7924b75bc3bbb55a4dacdbdccf372cf20c3
6,S6_Minecraft_LONGFORM_1080p_part02.bin,29360128,418883621df91e1fb24a18d2af3141c7fdd8783aca28020470ba591440c0f3a2
6,S6_Minecraft_LONGFORM_1080p_part03.bin,29360128,19c8f3bcb0e99510349dbb4f810dcef2cd2720340e7f06f31ed9fdac5a14720b
6,S6_Minecraft_LONGFORM_1080p_part04.bin,29360128,0578c66c609c74fac6daa192d4af4a143dcb392314e408e91187d32eea100cf0
6,S6_Minecraft_LONGFORM_1080p_part05.bin,29360128,9cc893c5304a16e7321adda43cfbb25b601830771af9be714b5c4dd754e06c6d
6,S6_Minecraft_LONGFORM_1080p_part06.bin,10208947,0326524082068be191ed0a4bdc2e93ee411f004502f815c878d964f585f60f8c
7,S7_Doctor_LONGFORM_1080p_part00.bin,29360128,9faf154fad4c7c252368047e22ad78a3ce9db8a99dc9652fde12930a41ca59a8
7,S7_Doctor_LONGFORM_1080p_part01.bin,29360128,ce77d8053803387f99c7ac6171363ca329640cd71604d6c67ef55bf751715a0f
7,S7_Doctor_LONGFORM_1080p_part02.bin,29360128,f0229aa675f155f7c69f9057c644eb4fd06fedc5f2d4a7ade58e57c70e2fb663
7,S7_Doctor_LONGFORM_1080p_part03.bin,29360128,c5ac12626169d12fee6e1bf959d8ba8eaacb88fbd2648749840430f29136b5d7
7,S7_Doctor_LONGFORM_1080p_part04.bin,29360128,2d4f3c6aed4b0aff487bc27ed795143077aa46699037a2d397ab43a05b7f1c39
7,S7_Doctor_LONGFORM_1080p_part05.bin,29360128,dc877d041a25662509caa269c6256125a11f8fe4fe9be28ab181d72a56504e8e
7,S7_Doctor_LONGFORM_1080p_part06.bin,23769598,2fd8a7ea6c6f753923d5ff07ef8c8c7fa2247e6a941e902a9b5afd5b468ac965
8,S8_NASA_LONGFORM_1080p_part00.bin,29360128,293b519951dc8e7bbe3b440a63ba465adfd1693da1eda4e6d174849f07b8b35c
8,S8_NASA_LONGFORM_1080p_part01.bin,29360128,b36d2987a5e3d171e0e749ca2846494b9ce572b0a6e7a9cfae5a479d54d0d249
8,S8_NASA_LONGFORM_1080p_part02.bin,29360128,86353de0bbb3c22cf923614b3e538f43c74b20e3f97f1197331addc1dcb44f66
8,S8_NASA_LONGFORM_1080p_part03.bin,29360128,9c38865f2f2a85412cb528f5c5d8a456cef0ec51aaf7e2674087bf887e3a6af7
8,S8_NASA_LONGFORM_1080p_part04.bin,29360128,e4d828d0f7ab92271ac9ef2b693039d4f4b98ff0c04dfdbf1838dd55c2396c6a
8,S8_NASA_LONGFORM_1080p_part05.bin,29360128,bd7cb3a50aa035f386e2e1cc5c20b11c6ff95835353191fae7cab5e84108dc5c
8,S8_NASA_LONGFORM_1080p_part06.bin,15391128,2a7e06e7f27685a6c6fb2f8b69d71d4a564a3986f44898233ec1989ab948e61a
9,S9_Santa_LONGFORM_1080p_part00.bin,29360128,d2e9980fcd80a81eb95fb6212731de34abe6d46113ce6ed0a6ad66aa8b96b7d4
9,S9_Santa_LONGFORM_1080p_part01.bin,29360128,861d8fecdc5d2a8a43d54525b0d50fa6254c85a59802e82dc34f6db096dd1985
9,S9_Santa_LONGFORM_1080p_part02.bin,29360128,e44d9358fc058a2a06e30bc38e5925f6a60ba67d113a25ea9a80ffedca9ac7e0
9,S9_Santa_LONGFORM_1080p_part03.bin,29360128,4cfe822d27c760013e675eb4e9dc4cc7a83f133cdd88ac481f15fce5d104db30
9,S9_Santa_LONGFORM_1080p_part04.bin,29360128,77906bd0122087ded424c06321a7af3fad5d2bbf15acd4b52fb4ed8d1e432823
9,S9_Santa_LONGFORM_1080p_part05.bin,29360128,b81acdb651b255217a14433fbb697e5ab49d7a445fbdf49046cf1be1262d8bd6
9,S9_Santa_LONGFORM_1080p_part06.bin,628887,49c27353ccb678f09be13a8815095da69cc0be94a65f534e403d7cfb52322380
10,NPC_LONGFORM_part00.bin,29360128,c4fc4c4c266bbc44818a3537f5e11b8579d9cfa7c23e9f5b2a7589c678969bb5
10,NPC_LONGFORM_part01.bin,29360128,d01cc33434e51acc1834cf1cb23917f773c834a5bba70a95fa39bbb71d9b4122
10,NPC_LONGFORM_part02.bin,29360128,0b738208ca94a372c6ed0d02abbb7d89190ae81818d66c67ff51d467159b069a
10,NPC_LONGFORM_part03.bin,29360128,ddf4e06c5f35eff8127549d7a9801f87d2aa8a351f56d8d8770ddbb97687ba98
10,NPC_LONGFORM_part04.bin,29360128,98f3b6783db213c9312c37a7f300aac532bc408a970046276dd9695c6cc99087
10,NPC_LONGFORM_part05.bin,29360128,ee4747d52795d71e140964924035de698e0d6271b27076b9f60e95e1639781d5
10,NPC_LONGFORM_part06.bin,7986481,27d2366dcc6bc0caf7b632bb049bb73519214cf42329337ec8eee33b77591a3b
11,S11_Interactive_1080p_part00.bin,29360128,8b843cb9a1edb5af93a1840d2eb563a04faf5fe76423f92c8257cc3bb0108600
11,S11_Interactive_1080p_part01.bin,29360128,0197c3107a1d471d3a51c84caeaed3533bdd9192c1f6fa39e91216d24fd3334d
11,S11_Interactive_1080p_part02.bin,29360128,04934f455d3a63aa225f5503786f2243b46db7c776284872b0a9ee0c6afe1c74
11,S11_Interactive_1080p_part03.bin,29360128,29e3dfd353b04aea67a6e581f1aa4130d52a49c8528fdeb50e2ae0fe9f68b79d
11,S11_Interactive_1080p_part04.bin,29360128,7864c603ead1d70b31d1cc5609c452ad2d11b0afc2507b77dbfc5a648dc559ad
11,S11_Interactive_1080p_part05.bin,29360128,7497664748bfc5d4e64e767269b366a7c32568879a4b4e64863f25f1dd1c962a
11,S11_Interactive_1080p_part06.bin,29360128,0ebe275892d3036a5e5c004250e940b739f402e399e3d61186ee561596ca9b7b
11,S11_Interactive_1080p_part07.bin,29360128,488570decda39908904496a0338d439d3c0856096c9a419be27901a3c0589ae9
11,S11_Interactive_1080p_part08.bin,29360128,e5bb1af908e67e4eeebec866f2a25e5bbdd5b209c3396f91a3e45faed82f48d3
11,S11_Interactive_1080p_part09.bin,29360128,78ff504b679647ec5c1168052aade082ac5f3b9d7121e3d36026732c0d5deff4
11,S11_Interactive_1080p_part10.bin,21829273,4ef3e56144cb0c6424858f921aaa5e71bde807332405d1bbe7bd8ffa1445d51d
12,Born20k_Long_part00.bin,29360128,827b7dbcbc28e4b375bc07847f0a4d095b72f0f56d529f5fa81636a078ef87f5
12,Born20k_Long_part01.bin,29360128,fb6e86c2ff1c1c62f03339879ba2f7a5dc7c7558a9315ab7123a3d166f920686
12,Born20k_Long_part02.bin,29360128,21b9dd87cdcd72337f1580429cf6b8217bcddebb5eb3cbb40eaf553d92f252c8
12,Born20k_Long_part03.bin,29360128,1e1692c1f18ef1eb52171a67011ad9d527ec7d2552e4590a3f48a2404b8d71e1
12,Born20k_Long_part04.bin,29360128,79ee7ef10d8d5053d0310f7ebbfc618c0b723dfc7c33875281a30b0ba94d002e
12,Born20k_Long_part05.bin,29360128,2c66edf9d7319651e80f8786821bf3ce9f642d2a9adb46c91baffb0c3405ffbb
12,Born20k_Long_part06.bin,18405738,dbf226cac78387f39caa4baec9bf3fb4d1164b7a9efbbbab7ffb205ffa84dd68
13,Viking_Long_part00.bin,29360128,5c15b9959733bb9feec986502425ab7f52dd1a139c80e6d3bdaa2c55151e0131
13,Viking_Long_part01.bin,29360128,2266b0cec6599d39351fcf166083f04685ef828843966928046e22ec6d623710
13,Viking_Long_part02.bin,29360128,00ee12c93b2704221ebef6f4abdcbd3c4cff90ac5d04a0345a2b6000debca11f
13,Viking_Long_part03.bin,29360128,316d8e7d7e21a83d67605e598e0f87eacd8c26fb8fb90485f11010c0306d448f
13,Viking_Long_part04.bin,29360128,2f4a014dd3500aa416af3ef05e954a2e0045d88d349e19ecee04ba2b17341884
13,Viking_Long_part05.bin,29360128,bd4e12224f5bed05a189e848ba2b08643a05edec7b06526c484bf8d964ea190e
13,Viking_Long_part06.bin,6879239,67ff4713cd5b0e6bd8eb01b492b744d7798998c7158e8977581ddf6dba78f3a6
14,Plague_Long_part00.bin,29360128,a644f905da969fd8e65101b18526f410af04bb17f73529f0327ae0153a0865ab
14,Plague_Long_part01.bin,29360128,ae69312d00ec26c3cd052a35d22eb6f72b90ebf86c291af7bae162521d2ce38a
14,Plague_Long_part02.bin,29360128,74dd445e11980a97c7202cec6486362b1934c526d0f16c0202c4b2206666784b
14,Plague_Long_part03.bin,29360128,3e50be20962016ad3412181c9d00864d498cea16772b9b4b0ea558442864ce59
14,Plague_Long_part04.bin,29360128,87fc1e29cdbbc7a3bc22fc4805067380c717ffa884ec013a6ee03fc8df5212c2
14,Plague_Long_part05.bin,26832875,2ec453300405ed2f3d42b5743bf1f59d6a00cf78263825e1d3012bd446834408
15,Rome_Long_part00.bin,29360128,9e26b371ee8ca6b5f409cdc7d23779823dcfcc504b8d5a265756ca3f6d3d20e4
15,Rome_Long_part01.bin,29360128,c17355f3a2b09611a2d7edb1f6b59d75ff470c99a5e4d249b057c4c7fc9b65fb
15,Rome_Long_part02.bin,29360128,08aa025b8fde45588ef0727c0906ac50811de656f6728412d20256c3e576f3bc
15,Rome_Long_part03.bin,29360128,bbf0fdd9c379c0e03f75bba2a7839a08766d22d56e866742a9c8288acec55f8d
15,Rome_Long_part04.bin,29360128,3cb07c5669bb14d63542c6c48a7ee7f79925284173387c94e051cbd6dc60b6c7
15,Rome_Long_part05.bin,26466699,6605464e41eb996bf92d83f583645c13f2c61f06a22e37fd6d46b295586400b7
16,Samurai_Long_part00.bin,29360128,c999d0c7497148dad12df71348ec609db911a8fcea19e10c070f4292214d9a4c
16,Samurai_Long_part01.bin,29360128,c6f87f673e3975e3ed2392d02accf80a510cf49b52607b7e419d3b155cf99ce6
16,Samurai_Long_part02.bin,29360128,f2616f77bae3d2b5bd9f9381a5b25ace17ab13de862714364b8deeacfd685af8
16,Samurai_Long_part03.bin,29360128,a50f18b2d066db5571abc006fbaf4a10ee7514feff688b12dd7c05a3fc555609
16,Samurai_Long_part04.bin,29360128,8fd3e1f0a0cc93363a04a705e5e599827f5a6cc5831babb6923822c9169d88f0
16,Samurai_Long_part05.bin,18265335,0fbf11c23f464697b101c5f52603490e6f496e25a6ac6eab8eadf8362efe9a95
17,Pharaoh_Long_part00.bin,29360128,55360922091e6ff2308829411685c8e93b8084406635c51a46d76931272f3adc
17,Pharaoh_Long_part01.bin,29360128,e209757f02d3550a93944d042a9fa8cac073c61077d732f3ae76ff2600cc097e
17,Pharaoh_Long_part02.bin,29360128,eae787af08ea8d410b2122594902ac5464237999a2d16121156528477bfd0d4c
17,Pharaoh_Long_part03.bin,29360128,6af0e9468c85defa1f2fbd9b9f2327cec0f29645fa0f69e1bf6392f6a9f44dec
17,Pharaoh_Long_part04.bin,29360128,c0cff0eac7f37c2609f4b531d1ed1f46290ad2f21abb060a6e8da39c9f9789df
17,Pharaoh_Long_part05.bin,29360128,45be3f1a7a88e0ad7cd7970ad6921a224705804a5e48d42f03e3f5ef9a40365f
17,Pharaoh_Long_part06.bin,449538,2195c2285ce69d94a7d1888c716221512c7a49eceafddb666a081e7a28a91bbe
18,NPC_Long_part00.bin,29360128,024d53a900fbf43aa9b5aa2fff2b5512cc17a141824ac7648ac30212e82bf6f3
18,NPC_Long_part01.bin,29360128,dfb5d0f353cd247570d937c159b5219c23926927f9a345ce148f9783f0c47c67
18,NPC_Long_part02.bin,29360128,557cf0fdea741f70a7982e24c9cee1a333bbf5a3959c9208f1612675403dba50
18,NPC_Long_part03.bin,29360128,c8224daf5bcd811198e44bb24b595117d0afaca674007f909b0242cec12673ba
18,NPC_Long_part04.bin,29360128,aa3aa596094ef1ade4a4d0ac18c977a17fa1d9e0f4279fa56aac52a136cb2e10
18,NPC_Long_part05.bin,12921238,dc0acbf4b0e4f47e760474deadc1ce004a15e2d1bdba3d70b6f3ecd86c115e91
19,Cube_part00.bin,29360128,9ecfda583131a81051916bf6df1e05dd215c6f55cdc0bd1c9124bf3387782c16
19,Cube_part01.bin,29360128,ce94f5eb17a3e1406ad8ea2130ca629a7749e008c71f136c11eadda3d628c681
19,Cube_part02.bin,29360128,458eb7a13b6449e13b94d027bcddabd989bcc1b210494138134ab918f13f9961
19,Cube_part03.bin,29360128,c84b404ebe27a7fdeef2f08df84ac1fe21168d1c2cb738b45cf8c26df2d89f01
19,Cube_part04.bin,29360128,b412715d02216d5ad31f4996a27725ebe3deec31cf1c567ccb392e46c9203347
19,Cube_part05.bin,9154738,6ac29ecf25081dc007f033baf2be759eb90bfd8a0b89f3d45461b413c7b8916e
20,LastHuman_part00.bin,29360128,0f4e91086dddf039fdcdbf4e1904d07a2f08fbd5bd0d357877d036c78ddc5056
20,LastHuman_part01.bin,29360128,5a361bec390174b91da2a8b49dd8ace3c5fe787bf5850bef3474a61af41fd9c3
20,LastHuman_part02.bin,29360128,7cf78c1c1e7cc0a607cd6e55d81108bb6f40fd03b3abe6aa41d8c3eb9981a90b
20,LastHuman_part03.bin,29360128,ffe1ba0a35da729357da14e8ed9da3c3f41fc155bb5b08442db579523a91ba4d
20,LastHuman_part04.bin,24535833,2f48074348f904758363a74e102fbeabe56a10a151b1b093188b50d06c19c87a
21,AI_part00.bin,29360128,a6f172cf9adfd3fa6c64095974d2b7fdbd118d66ee8e668e6a390871ba7d604c
21,AI_part01.bin,29360128,cca16d05a4968979200b12db1ee2ff638ebf4f730eeb75051b4ac27c243640c8
21,AI_part02.bin,29360128,eeeda76abf82fef285213de296ac253884476518fea2bd0724ba542db0ae8123
21,AI_part03.bin,29360128,79973999dfc62edb3c9758833d64d1dc5218c75422bb44d7e0cc3a802189cdf7
21,AI_part04.bin,8248341,12f5ca67f1cf858de5c364e011c10bae5a86abd7480b4180cb1cae8eba03157c
'@

$manifest = @()
foreach ($line in ($manifestText -split "`r?`n")) {
  if ($line.Trim() -eq '') { continue }
  $p = $line.Split(',')
  $manifest += [pscustomobject]@{ Series = [int]$p[0]; Name = $p[1]; Size = [int64]$p[2]; Hash = $p[3] }
}
if ($Series -and $Series.Count -gt 0) { $manifest = $manifest | Where-Object { $Series -contains $_.Series } }

function Get-CleanName([string]$n) {
  # "S6_Minecraft_LONGFORM_1080p_part03 (1).bin"  ->  "S6_Minecraft_LONGFORM_1080p_part03.bin"
  $c = $n -replace '\s*\(\d+\)(?=\.[^.]+$)', ''
  $c = $c -replace '\s*-\s*Copy(?:\s*\(\d+\))?(?=\.[^.]+$)', ''
  $c = $c -replace '\s+copy(?:\s*\d+)?(?=\.[^.]+$)', ''
  return $c
}

Write-Host ""
Write-Host "Scanning $Folder ..." -ForegroundColor Cyan
$files = Get-ChildItem -LiteralPath $Folder -Recurse -File -ErrorAction SilentlyContinue |
         Where-Object { $_.Extension -ieq '.bin' -or $_.Name -match '\.bin\.(crdownload|part|tmp|download)$' }

$found = @{}        # clean lower-case name -> list of files
$partial = @()      # unfinished browser downloads
foreach ($f in $files) {
  if ($f.Name -match '\.bin\.(crdownload|part|tmp|download)$') { $partial += $f; continue }
  $key = (Get-CleanName $f.Name).ToLower()
  if (-not $found.ContainsKey($key)) { $found[$key] = @() }
  $found[$key] += $f
}

$report = New-Object System.Collections.Generic.List[string]
$todo   = New-Object System.Collections.Generic.List[string]
$report.Add("Paradox Reels - long-form .bin check")
$report.Add("Date:   " + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
$report.Add("Folder: $Folder")
$report.Add("Mode:   " + $(if ($Deep) { 'size + SHA-256' } else { 'size only' }))
$report.Add("")

$expectedKeys = @{}
$sumOk = 0; $sumMissing = 0; $sumBad = 0; $sumDup = 0
$seriesRows = @()

foreach ($sg in ($manifest | Group-Object Series | Sort-Object { [int]$_.Name })) {
  $s = [int]$sg.Name
  $ok = 0; $miss = @(); $bad = @(); $dup = @()
  foreach ($m in $sg.Group) {
    $k = $m.Name.ToLower(); $expectedKeys[$k] = $true
    if (-not $found.ContainsKey($k)) { $miss += $m; continue }
    $cands = @($found[$k])
    $good = $null
    foreach ($c in $cands) {
      if ($c.Length -eq $m.Size) {
        if ($Deep) {
          $h = (Get-FileHash -LiteralPath $c.FullName -Algorithm SHA256).Hash.ToLower()
          if ($h -ne $m.Hash) { continue }
        }
        $good = $c; break
      }
    }
    if ($good) {
      $ok++
      if ($cands.Count -gt 1) { $dup += ($cands | Where-Object { $_.FullName -ne $good.FullName }) }
    } else {
      $bad += [pscustomobject]@{ M = $m; Files = $cands }
    }
  }
  $total = $sg.Group.Count
  $state = if ($miss.Count -eq 0 -and $bad.Count -eq 0) { 'COMPLETE' } elseif ($ok -eq 0 -and $bad.Count -eq 0) { 'NOT FOUND' } else { 'INCOMPLETE' }
  $seriesRows += [pscustomobject]@{ Series = "S$s"; Parts = "$ok / $total"; Missing = $miss.Count; WrongSize = $bad.Count; Duplicates = $dup.Count; Status = $state }
  $sumOk += $ok; $sumMissing += $miss.Count; $sumBad += $bad.Count; $sumDup += $dup.Count

  $report.Add("---- S$s : $state ($ok of $total parts good) ----")
  foreach ($m in $miss) { $report.Add("  MISSING     $($m.Name)   (should be $($m.Size) bytes)"); $todo.Add($m.Name) }
  foreach ($b in $bad) {
    foreach ($c in $b.Files) {
      $why = if ($c.Length -ne $b.M.Size) { "size $($c.Length), should be $($b.M.Size)" } else { 'size is right but SHA-256 does not match (corrupt)' }
      $report.Add("  BAD FILE    $($b.M.Name)   -> $why   [$($c.FullName)]")
    }
    $todo.Add($b.M.Name)
  }
  foreach ($d in $dup) { $report.Add("  DUPLICATE   $($d.Name)   [$($d.FullName)]   (safe to delete, a good copy exists)") }
  $report.Add("")
}

# files that are .bin but not in the manifest
$extras = @()
foreach ($k in $found.Keys) { if (-not $expectedKeys.ContainsKey($k)) { $extras += $found[$k] } }
if (-not ($Series -and $Series.Count -gt 0)) {
  if ($extras.Count -gt 0) {
    $report.Add("---- .bin files that are NOT part of the S1-S21 long-form list ----")
    foreach ($e in $extras) { $report.Add("  UNKNOWN     $($e.Name)   [$($e.FullName)]") }
    $report.Add("")
  }
}
if ($partial.Count -gt 0) {
  $report.Add("---- Unfinished browser downloads (re-download these) ----")
  foreach ($p in $partial) { $report.Add("  UNFINISHED  $($p.Name)   [$($p.FullName)]") }
  $report.Add("")
}

$report.Add("==== SUMMARY ====")
$report.Add("Good parts: $sumOk   Missing: $sumMissing   Wrong/corrupt: $sumBad   Duplicates: $sumDup")
$report.Add("")

# console view
Write-Host ""
$seriesRows | Format-Table -AutoSize | Out-String | Write-Host
if ($todo.Count -eq 0) {
  Write-Host "All checked long-form parts are present and correct." -ForegroundColor Green
} else {
  Write-Host "$($todo.Count) part(s) need to be downloaded again:" -ForegroundColor Yellow
  foreach ($t in $todo) { Write-Host "   $t" -ForegroundColor Yellow }
}
if ($sumDup -gt 0)    { Write-Host "$sumDup duplicate file(s) found (see report)." -ForegroundColor DarkYellow }
if ($partial.Count -gt 0) { Write-Host "$($partial.Count) unfinished download(s) found (see report)." -ForegroundColor DarkYellow }

$reportPath = Join-Path $Folder 'LONGFORM_CHECK_REPORT.txt'
$todoPath   = Join-Path $Folder 'MISSING_LONGFORM_LIST.txt'
$report | Set-Content -LiteralPath $reportPath -Encoding UTF8
if ($todo.Count -gt 0) { ($todo | Sort-Object -Unique) | Set-Content -LiteralPath $todoPath -Encoding UTF8 }
elseif (Test-Path -LiteralPath $todoPath) { Remove-Item -LiteralPath $todoPath -Force }

Write-Host ""
Write-Host "Report saved: $reportPath" -ForegroundColor Cyan
if ($todo.Count -gt 0) { Write-Host "To-download list: $todoPath" -ForegroundColor Cyan }
Write-Host ""
if (-not $NoPause) { Read-Host "Press Enter to close" | Out-Null }
