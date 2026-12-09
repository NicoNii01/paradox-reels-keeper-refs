<#
  PARADOX_FIX_EVERYTHING.ps1  -  one script that tidies, checks and merges (Series 1-21)

  What it does, in order
    1. SCAN      looks through the whole folder (and all sub folders)
    2. CHECK     compares every long-form .bin part, every Short and every finished
                 long-form .mp4 with the original (exact size + SHA-256 fingerprint).
                 Anything cut short, damaged or half downloaded is flagged as CORRUPT.
    3. TIDY      moves files into   S## Title \ Long-form parts | Shorts | Long-form video
                 corrupt files go to   _Corrupt      browser copies "name (1)" go to   _Duplicates
                 thumb_*.png go to     Thumbnails
    4. MERGE     joins every COMPLETE set of parts into its .mp4, then re-checks the
                 result against the original. A merged video that fails the check is not kept.
    5. REPORT    FIX_REPORT.txt (everything) and DOWNLOAD_AGAIN.txt (what to download again)

  Safety
    - It NEVER deletes your files and never overwrites one. The only thing it deletes is its
      own half-finished temporary merge file if a merge fails.
    - It shows a plan first and waits for you to type Y (unless you use -Yes).
    - Files it does not recognise are left exactly where they are.

  Options
    -Folder <path>   folder to work in (default: where this script is)
    (v2: identical thumbnail copies such as "thumb_X (1).png" now go to _Duplicates)
    -DryRun          only show what would happen, change nothing
    -Quick           check sizes only (fast). Default also checks SHA-256 (slower, finds hidden damage)
    -Series 6,8      only these series
    -Yes             do not ask for confirmation
    -NoPause         do not wait for Enter at the end
#>
param(
  [string]$Folder = $PSScriptRoot,
  [switch]$DryRun,
  [switch]$Quick,
  [int[]]$Series,
  [switch]$Yes,
  [switch]$NoPause
)
$ErrorActionPreference = 'Continue'
if ([string]::IsNullOrWhiteSpace($Folder)) { $Folder = (Get-Location).Path }
if (-not (Test-Path -LiteralPath $Folder)) { Write-Host "Folder not found: $Folder" -ForegroundColor Red; if (-not $NoPause) { Read-Host 'Press Enter' | Out-Null }; exit 1 }
$Folder = (Resolve-Path -LiteralPath $Folder).Path
$sep = [System.IO.Path]::DirectorySeparatorChar

# series,kind,name,size,sha256,title        (kind: part | short | video)
$manifestText = @'
1,part,S1_Rewind_LONGFORM_1080p_part00.bin,29360128,2d0b9867b8167365989042c4053ae3090e3c7a4559900ba528cf685c03368678,Rewind
1,part,S1_Rewind_LONGFORM_1080p_part01.bin,29360128,e88ae64673f583aa4b72854deeaf501fcd5eb27dd5593efd849022f4b62af328,Rewind
1,part,S1_Rewind_LONGFORM_1080p_part02.bin,29360128,7f083847cc7aa313f6949bac4c87100ebe8aa18eba5b573ea8e83e9079366f83,Rewind
1,part,S1_Rewind_LONGFORM_1080p_part03.bin,29360128,fa80558c337fd35281cf5930473681492e67b761d5d9d705ad69370347ae810e,Rewind
1,part,S1_Rewind_LONGFORM_1080p_part04.bin,29360128,4747221d7f7c78548fc4b856e854c022761edf65f969877b13b6122a5cc1a607,Rewind
1,part,S1_Rewind_LONGFORM_1080p_part05.bin,29360128,ce858d1e9ed62e5c0bf1b60eeac2cea434d39e94f875aae7e0f544dc161e0054,Rewind
1,part,S1_Rewind_LONGFORM_1080p_part06.bin,10894017,5e1305a37a47fb7735a98e418485aec2130363ff43e0fb42aadb52894c00d2ba,Rewind
2,part,S2_Fortnite_LONGFORM_1080p_part00.bin,29360128,502cb090aa84204fb355414e7ea59fe0dbf6878babe599417e9ab961259afda4,Fortnite
2,part,S2_Fortnite_LONGFORM_1080p_part01.bin,29360128,1d4e8d8d44c2e6060daebcb4ebe4011e644eca46af143dfa2d38fed18008aecd,Fortnite
2,part,S2_Fortnite_LONGFORM_1080p_part02.bin,29360128,b9ac55221682828d2681894be1467b5835142337661ad2054956b905263d47dc,Fortnite
2,part,S2_Fortnite_LONGFORM_1080p_part03.bin,29360128,1620be1a3ec000d60ef27ef5cc533f5fc1949c2c12aabf5036b5893dc1d8a6d9,Fortnite
2,part,S2_Fortnite_LONGFORM_1080p_part04.bin,29360128,5c92f02966968cf3d6475cfe4cfb8eb34c12ea8c89e85edadc38eaf8150f6c17,Fortnite
2,part,S2_Fortnite_LONGFORM_1080p_part05.bin,26670574,76eff2c72e798ae7373db43454c8ebcbb1d6812b0d694fc61982bb237762109d,Fortnite
3,part,S3_LoL_LONGFORM_1080p_part00.bin,29360128,d130ad65ece75565bf37f19ee978fed4d84c94aafe982eedbdd10056ac22f51b,LoL
3,part,S3_LoL_LONGFORM_1080p_part01.bin,29360128,12457231706aa6608a9b72adde80bcdbec3d2b3b64d1b628ed07397566276ae5,LoL
3,part,S3_LoL_LONGFORM_1080p_part02.bin,29360128,8aa6c66f13925b000fc83e27cd9d620fbf52945a658e327bcbde18ad147c08aa,LoL
3,part,S3_LoL_LONGFORM_1080p_part03.bin,29360128,741ea1f2ce843b6deb3b26227cc480ceb94701a630dec0cad318c71d2e440f08,LoL
3,part,S3_LoL_LONGFORM_1080p_part04.bin,29360128,edc25d17c5bd93988f9d0cd212ec177fb73c107592224c026594aa948dbad5d7,LoL
3,part,S3_LoL_LONGFORM_1080p_part05.bin,29360128,13d0564e7bf031c8b71e3f7825755598bc305349acd02d810f9c32f9cc7b1473,LoL
3,part,S3_LoL_LONGFORM_1080p_part06.bin,10239208,27b3949afa495d088259a6aec7e77173e0b6adcb3c9b0fa5d370a690795c6e2b,LoL
4,part,S4_Stocks_LONGFORM_1080p_part00.bin,29360128,9a530f3c3687abc9d7af07893d960f2286e516888adfb8336032547c19108ed7,Stocks
4,part,S4_Stocks_LONGFORM_1080p_part01.bin,29360128,a096c254fdded7bd645c41ac02d029db611061bd70a7819fae9a3c724bb5fc8a,Stocks
4,part,S4_Stocks_LONGFORM_1080p_part02.bin,29360128,93cd3c62559729f105c2ba4ce847fbe260d1758fce984789fa99b0190b38b9d8,Stocks
4,part,S4_Stocks_LONGFORM_1080p_part03.bin,29360128,7f6575de395ca949a458dc40569ff2ae8f2de496b96a6c7ac6604a43b57ba497,Stocks
4,part,S4_Stocks_LONGFORM_1080p_part04.bin,29360128,913b026c370c725a2e303e56cedfd9cb3458650cf07a7f247fef6d0fd23b4f17,Stocks
4,part,S4_Stocks_LONGFORM_1080p_part05.bin,29360128,452b7dacb4b28ebc4f9fafe80613df6344e51d33408522dd13db01e302bc6f01,Stocks
4,part,S4_Stocks_LONGFORM_1080p_part06.bin,26746925,704467fe261810cf2dd642b4fe1226e3377fee5c7fcca01b521eee7424de8e0f,Stocks
5,part,S5_Crypto_LONGFORM_1080p_part00.bin,29360128,741f88d4ebb4f2ffe1c8293194a3a23d8b7bbbf0089958758a34062cbf3540ad,Crypto
5,part,S5_Crypto_LONGFORM_1080p_part01.bin,29360128,d9c2df3f5b05ec9754e860bf9586b875d8e2609d6d55afed42095b9d7ebd19ba,Crypto
5,part,S5_Crypto_LONGFORM_1080p_part02.bin,29360128,edc7ac7bb3b70a1d7c5a01f30c9a5d22719ca95a15fc766f07ad45c960bdfbe0,Crypto
5,part,S5_Crypto_LONGFORM_1080p_part03.bin,29360128,94af932c99e602672415ec34b12c7a289ea0e2981e9ada138f7ec8762c531034,Crypto
5,part,S5_Crypto_LONGFORM_1080p_part04.bin,29360128,dc66ddad1ea31b61b77abe7104a1d668f12d6f4414e041f5850f1b1f3ade76e0,Crypto
5,part,S5_Crypto_LONGFORM_1080p_part05.bin,29360128,1c6ad52469a3b01abfc8751b1aba7ca27b545c008dc098c3d5d5fe392417d9af,Crypto
5,part,S5_Crypto_LONGFORM_1080p_part06.bin,20563330,3b4070d3335a28fa24e77d8ce0e2d8016e1f95a1914bf0fc887f942bd42493fc,Crypto
6,part,S6_Minecraft_LONGFORM_1080p_part00.bin,29360128,464801b5452e51fffb4d35237927eb9ef9e2c1286cb6b61d636ace2e2d9c25bb,Minecraft
6,part,S6_Minecraft_LONGFORM_1080p_part01.bin,29360128,cc002ea88d1fd75033e9b7c4020ee7924b75bc3bbb55a4dacdbdccf372cf20c3,Minecraft
6,part,S6_Minecraft_LONGFORM_1080p_part02.bin,29360128,418883621df91e1fb24a18d2af3141c7fdd8783aca28020470ba591440c0f3a2,Minecraft
6,part,S6_Minecraft_LONGFORM_1080p_part03.bin,29360128,19c8f3bcb0e99510349dbb4f810dcef2cd2720340e7f06f31ed9fdac5a14720b,Minecraft
6,part,S6_Minecraft_LONGFORM_1080p_part04.bin,29360128,0578c66c609c74fac6daa192d4af4a143dcb392314e408e91187d32eea100cf0,Minecraft
6,part,S6_Minecraft_LONGFORM_1080p_part05.bin,29360128,9cc893c5304a16e7321adda43cfbb25b601830771af9be714b5c4dd754e06c6d,Minecraft
6,part,S6_Minecraft_LONGFORM_1080p_part06.bin,10208947,0326524082068be191ed0a4bdc2e93ee411f004502f815c878d964f585f60f8c,Minecraft
7,part,S7_Doctor_LONGFORM_1080p_part00.bin,29360128,9faf154fad4c7c252368047e22ad78a3ce9db8a99dc9652fde12930a41ca59a8,Doctor
7,part,S7_Doctor_LONGFORM_1080p_part01.bin,29360128,ce77d8053803387f99c7ac6171363ca329640cd71604d6c67ef55bf751715a0f,Doctor
7,part,S7_Doctor_LONGFORM_1080p_part02.bin,29360128,f0229aa675f155f7c69f9057c644eb4fd06fedc5f2d4a7ade58e57c70e2fb663,Doctor
7,part,S7_Doctor_LONGFORM_1080p_part03.bin,29360128,c5ac12626169d12fee6e1bf959d8ba8eaacb88fbd2648749840430f29136b5d7,Doctor
7,part,S7_Doctor_LONGFORM_1080p_part04.bin,29360128,2d4f3c6aed4b0aff487bc27ed795143077aa46699037a2d397ab43a05b7f1c39,Doctor
7,part,S7_Doctor_LONGFORM_1080p_part05.bin,29360128,dc877d041a25662509caa269c6256125a11f8fe4fe9be28ab181d72a56504e8e,Doctor
7,part,S7_Doctor_LONGFORM_1080p_part06.bin,23769598,2fd8a7ea6c6f753923d5ff07ef8c8c7fa2247e6a941e902a9b5afd5b468ac965,Doctor
8,part,S8_NASA_LONGFORM_1080p_part00.bin,29360128,293b519951dc8e7bbe3b440a63ba465adfd1693da1eda4e6d174849f07b8b35c,NASA
8,part,S8_NASA_LONGFORM_1080p_part01.bin,29360128,b36d2987a5e3d171e0e749ca2846494b9ce572b0a6e7a9cfae5a479d54d0d249,NASA
8,part,S8_NASA_LONGFORM_1080p_part02.bin,29360128,86353de0bbb3c22cf923614b3e538f43c74b20e3f97f1197331addc1dcb44f66,NASA
8,part,S8_NASA_LONGFORM_1080p_part03.bin,29360128,9c38865f2f2a85412cb528f5c5d8a456cef0ec51aaf7e2674087bf887e3a6af7,NASA
8,part,S8_NASA_LONGFORM_1080p_part04.bin,29360128,e4d828d0f7ab92271ac9ef2b693039d4f4b98ff0c04dfdbf1838dd55c2396c6a,NASA
8,part,S8_NASA_LONGFORM_1080p_part05.bin,29360128,bd7cb3a50aa035f386e2e1cc5c20b11c6ff95835353191fae7cab5e84108dc5c,NASA
8,part,S8_NASA_LONGFORM_1080p_part06.bin,15391128,2a7e06e7f27685a6c6fb2f8b69d71d4a564a3986f44898233ec1989ab948e61a,NASA
9,part,S9_Santa_LONGFORM_1080p_part00.bin,29360128,d2e9980fcd80a81eb95fb6212731de34abe6d46113ce6ed0a6ad66aa8b96b7d4,Santa
9,part,S9_Santa_LONGFORM_1080p_part01.bin,29360128,861d8fecdc5d2a8a43d54525b0d50fa6254c85a59802e82dc34f6db096dd1985,Santa
9,part,S9_Santa_LONGFORM_1080p_part02.bin,29360128,e44d9358fc058a2a06e30bc38e5925f6a60ba67d113a25ea9a80ffedca9ac7e0,Santa
9,part,S9_Santa_LONGFORM_1080p_part03.bin,29360128,4cfe822d27c760013e675eb4e9dc4cc7a83f133cdd88ac481f15fce5d104db30,Santa
9,part,S9_Santa_LONGFORM_1080p_part04.bin,29360128,77906bd0122087ded424c06321a7af3fad5d2bbf15acd4b52fb4ed8d1e432823,Santa
9,part,S9_Santa_LONGFORM_1080p_part05.bin,29360128,b81acdb651b255217a14433fbb697e5ab49d7a445fbdf49046cf1be1262d8bd6,Santa
9,part,S9_Santa_LONGFORM_1080p_part06.bin,628887,49c27353ccb678f09be13a8815095da69cc0be94a65f534e403d7cfb52322380,Santa
10,part,NPC_LONGFORM_part00.bin,29360128,c4fc4c4c266bbc44818a3537f5e11b8579d9cfa7c23e9f5b2a7589c678969bb5,NPC
10,part,NPC_LONGFORM_part01.bin,29360128,d01cc33434e51acc1834cf1cb23917f773c834a5bba70a95fa39bbb71d9b4122,NPC
10,part,NPC_LONGFORM_part02.bin,29360128,0b738208ca94a372c6ed0d02abbb7d89190ae81818d66c67ff51d467159b069a,NPC
10,part,NPC_LONGFORM_part03.bin,29360128,ddf4e06c5f35eff8127549d7a9801f87d2aa8a351f56d8d8770ddbb97687ba98,NPC
10,part,NPC_LONGFORM_part04.bin,29360128,98f3b6783db213c9312c37a7f300aac532bc408a970046276dd9695c6cc99087,NPC
10,part,NPC_LONGFORM_part05.bin,29360128,ee4747d52795d71e140964924035de698e0d6271b27076b9f60e95e1639781d5,NPC
10,part,NPC_LONGFORM_part06.bin,7986481,27d2366dcc6bc0caf7b632bb049bb73519214cf42329337ec8eee33b77591a3b,NPC
11,part,S11_Interactive_1080p_part00.bin,29360128,8b843cb9a1edb5af93a1840d2eb563a04faf5fe76423f92c8257cc3bb0108600,Interactive
11,part,S11_Interactive_1080p_part01.bin,29360128,0197c3107a1d471d3a51c84caeaed3533bdd9192c1f6fa39e91216d24fd3334d,Interactive
11,part,S11_Interactive_1080p_part02.bin,29360128,04934f455d3a63aa225f5503786f2243b46db7c776284872b0a9ee0c6afe1c74,Interactive
11,part,S11_Interactive_1080p_part03.bin,29360128,29e3dfd353b04aea67a6e581f1aa4130d52a49c8528fdeb50e2ae0fe9f68b79d,Interactive
11,part,S11_Interactive_1080p_part04.bin,29360128,7864c603ead1d70b31d1cc5609c452ad2d11b0afc2507b77dbfc5a648dc559ad,Interactive
11,part,S11_Interactive_1080p_part05.bin,29360128,7497664748bfc5d4e64e767269b366a7c32568879a4b4e64863f25f1dd1c962a,Interactive
11,part,S11_Interactive_1080p_part06.bin,29360128,0ebe275892d3036a5e5c004250e940b739f402e399e3d61186ee561596ca9b7b,Interactive
11,part,S11_Interactive_1080p_part07.bin,29360128,488570decda39908904496a0338d439d3c0856096c9a419be27901a3c0589ae9,Interactive
11,part,S11_Interactive_1080p_part08.bin,29360128,e5bb1af908e67e4eeebec866f2a25e5bbdd5b209c3396f91a3e45faed82f48d3,Interactive
11,part,S11_Interactive_1080p_part09.bin,29360128,78ff504b679647ec5c1168052aade082ac5f3b9d7121e3d36026732c0d5deff4,Interactive
11,part,S11_Interactive_1080p_part10.bin,21829273,4ef3e56144cb0c6424858f921aaa5e71bde807332405d1bbe7bd8ffa1445d51d,Interactive
12,part,Born20k_Long_part00.bin,29360128,827b7dbcbc28e4b375bc07847f0a4d095b72f0f56d529f5fa81636a078ef87f5,Born20k
12,part,Born20k_Long_part01.bin,29360128,fb6e86c2ff1c1c62f03339879ba2f7a5dc7c7558a9315ab7123a3d166f920686,Born20k
12,part,Born20k_Long_part02.bin,29360128,21b9dd87cdcd72337f1580429cf6b8217bcddebb5eb3cbb40eaf553d92f252c8,Born20k
12,part,Born20k_Long_part03.bin,29360128,1e1692c1f18ef1eb52171a67011ad9d527ec7d2552e4590a3f48a2404b8d71e1,Born20k
12,part,Born20k_Long_part04.bin,29360128,79ee7ef10d8d5053d0310f7ebbfc618c0b723dfc7c33875281a30b0ba94d002e,Born20k
12,part,Born20k_Long_part05.bin,29360128,2c66edf9d7319651e80f8786821bf3ce9f642d2a9adb46c91baffb0c3405ffbb,Born20k
12,part,Born20k_Long_part06.bin,18405738,dbf226cac78387f39caa4baec9bf3fb4d1164b7a9efbbbab7ffb205ffa84dd68,Born20k
13,part,Viking_Long_part00.bin,29360128,5c15b9959733bb9feec986502425ab7f52dd1a139c80e6d3bdaa2c55151e0131,Viking
13,part,Viking_Long_part01.bin,29360128,2266b0cec6599d39351fcf166083f04685ef828843966928046e22ec6d623710,Viking
13,part,Viking_Long_part02.bin,29360128,00ee12c93b2704221ebef6f4abdcbd3c4cff90ac5d04a0345a2b6000debca11f,Viking
13,part,Viking_Long_part03.bin,29360128,316d8e7d7e21a83d67605e598e0f87eacd8c26fb8fb90485f11010c0306d448f,Viking
13,part,Viking_Long_part04.bin,29360128,2f4a014dd3500aa416af3ef05e954a2e0045d88d349e19ecee04ba2b17341884,Viking
13,part,Viking_Long_part05.bin,29360128,bd4e12224f5bed05a189e848ba2b08643a05edec7b06526c484bf8d964ea190e,Viking
13,part,Viking_Long_part06.bin,6879239,67ff4713cd5b0e6bd8eb01b492b744d7798998c7158e8977581ddf6dba78f3a6,Viking
14,part,Plague_Long_part00.bin,29360128,a644f905da969fd8e65101b18526f410af04bb17f73529f0327ae0153a0865ab,Black Death
14,part,Plague_Long_part01.bin,29360128,ae69312d00ec26c3cd052a35d22eb6f72b90ebf86c291af7bae162521d2ce38a,Black Death
14,part,Plague_Long_part02.bin,29360128,74dd445e11980a97c7202cec6486362b1934c526d0f16c0202c4b2206666784b,Black Death
14,part,Plague_Long_part03.bin,29360128,3e50be20962016ad3412181c9d00864d498cea16772b9b4b0ea558442864ce59,Black Death
14,part,Plague_Long_part04.bin,29360128,87fc1e29cdbbc7a3bc22fc4805067380c717ffa884ec013a6ee03fc8df5212c2,Black Death
14,part,Plague_Long_part05.bin,26832875,2ec453300405ed2f3d42b5743bf1f59d6a00cf78263825e1d3012bd446834408,Black Death
15,part,Rome_Long_part00.bin,29360128,9e26b371ee8ca6b5f409cdc7d23779823dcfcc504b8d5a265756ca3f6d3d20e4,Rome
15,part,Rome_Long_part01.bin,29360128,c17355f3a2b09611a2d7edb1f6b59d75ff470c99a5e4d249b057c4c7fc9b65fb,Rome
15,part,Rome_Long_part02.bin,29360128,08aa025b8fde45588ef0727c0906ac50811de656f6728412d20256c3e576f3bc,Rome
15,part,Rome_Long_part03.bin,29360128,bbf0fdd9c379c0e03f75bba2a7839a08766d22d56e866742a9c8288acec55f8d,Rome
15,part,Rome_Long_part04.bin,29360128,3cb07c5669bb14d63542c6c48a7ee7f79925284173387c94e051cbd6dc60b6c7,Rome
15,part,Rome_Long_part05.bin,26466699,6605464e41eb996bf92d83f583645c13f2c61f06a22e37fd6d46b295586400b7,Rome
16,part,Samurai_Long_part00.bin,29360128,c999d0c7497148dad12df71348ec609db911a8fcea19e10c070f4292214d9a4c,Samurai
16,part,Samurai_Long_part01.bin,29360128,c6f87f673e3975e3ed2392d02accf80a510cf49b52607b7e419d3b155cf99ce6,Samurai
16,part,Samurai_Long_part02.bin,29360128,f2616f77bae3d2b5bd9f9381a5b25ace17ab13de862714364b8deeacfd685af8,Samurai
16,part,Samurai_Long_part03.bin,29360128,a50f18b2d066db5571abc006fbaf4a10ee7514feff688b12dd7c05a3fc555609,Samurai
16,part,Samurai_Long_part04.bin,29360128,8fd3e1f0a0cc93363a04a705e5e599827f5a6cc5831babb6923822c9169d88f0,Samurai
16,part,Samurai_Long_part05.bin,18265335,0fbf11c23f464697b101c5f52603490e6f496e25a6ac6eab8eadf8362efe9a95,Samurai
17,part,Pharaoh_Long_part00.bin,29360128,55360922091e6ff2308829411685c8e93b8084406635c51a46d76931272f3adc,Pharaoh
17,part,Pharaoh_Long_part01.bin,29360128,e209757f02d3550a93944d042a9fa8cac073c61077d732f3ae76ff2600cc097e,Pharaoh
17,part,Pharaoh_Long_part02.bin,29360128,eae787af08ea8d410b2122594902ac5464237999a2d16121156528477bfd0d4c,Pharaoh
17,part,Pharaoh_Long_part03.bin,29360128,6af0e9468c85defa1f2fbd9b9f2327cec0f29645fa0f69e1bf6392f6a9f44dec,Pharaoh
17,part,Pharaoh_Long_part04.bin,29360128,c0cff0eac7f37c2609f4b531d1ed1f46290ad2f21abb060a6e8da39c9f9789df,Pharaoh
17,part,Pharaoh_Long_part05.bin,29360128,45be3f1a7a88e0ad7cd7970ad6921a224705804a5e48d42f03e3f5ef9a40365f,Pharaoh
17,part,Pharaoh_Long_part06.bin,449538,2195c2285ce69d94a7d1888c716221512c7a49eceafddb666a081e7a28a91bbe,Pharaoh
18,part,NPC_Long_part00.bin,29360128,024d53a900fbf43aa9b5aa2fff2b5512cc17a141824ac7648ac30212e82bf6f3,NPC 2
18,part,NPC_Long_part01.bin,29360128,dfb5d0f353cd247570d937c159b5219c23926927f9a345ce148f9783f0c47c67,NPC 2
18,part,NPC_Long_part02.bin,29360128,557cf0fdea741f70a7982e24c9cee1a333bbf5a3959c9208f1612675403dba50,NPC 2
18,part,NPC_Long_part03.bin,29360128,c8224daf5bcd811198e44bb24b595117d0afaca674007f909b0242cec12673ba,NPC 2
18,part,NPC_Long_part04.bin,29360128,aa3aa596094ef1ade4a4d0ac18c977a17fa1d9e0f4279fa56aac52a136cb2e10,NPC 2
18,part,NPC_Long_part05.bin,12921238,dc0acbf4b0e4f47e760474deadc1ce004a15e2d1bdba3d70b6f3ecd86c115e91,NPC 2
19,part,Cube_part00.bin,29360128,9ecfda583131a81051916bf6df1e05dd215c6f55cdc0bd1c9124bf3387782c16,Cube
19,part,Cube_part01.bin,29360128,ce94f5eb17a3e1406ad8ea2130ca629a7749e008c71f136c11eadda3d628c681,Cube
19,part,Cube_part02.bin,29360128,458eb7a13b6449e13b94d027bcddabd989bcc1b210494138134ab918f13f9961,Cube
19,part,Cube_part03.bin,29360128,c84b404ebe27a7fdeef2f08df84ac1fe21168d1c2cb738b45cf8c26df2d89f01,Cube
19,part,Cube_part04.bin,29360128,b412715d02216d5ad31f4996a27725ebe3deec31cf1c567ccb392e46c9203347,Cube
19,part,Cube_part05.bin,9154738,6ac29ecf25081dc007f033baf2be759eb90bfd8a0b89f3d45461b413c7b8916e,Cube
20,part,LastHuman_part00.bin,29360128,0f4e91086dddf039fdcdbf4e1904d07a2f08fbd5bd0d357877d036c78ddc5056,Last Human
20,part,LastHuman_part01.bin,29360128,5a361bec390174b91da2a8b49dd8ace3c5fe787bf5850bef3474a61af41fd9c3,Last Human
20,part,LastHuman_part02.bin,29360128,7cf78c1c1e7cc0a607cd6e55d81108bb6f40fd03b3abe6aa41d8c3eb9981a90b,Last Human
20,part,LastHuman_part03.bin,29360128,ffe1ba0a35da729357da14e8ed9da3c3f41fc155bb5b08442db579523a91ba4d,Last Human
20,part,LastHuman_part04.bin,24535833,2f48074348f904758363a74e102fbeabe56a10a151b1b093188b50d06c19c87a,Last Human
21,part,AI_part00.bin,29360128,a6f172cf9adfd3fa6c64095974d2b7fdbd118d66ee8e668e6a390871ba7d604c,AI
21,part,AI_part01.bin,29360128,cca16d05a4968979200b12db1ee2ff638ebf4f730eeb75051b4ac27c243640c8,AI
21,part,AI_part02.bin,29360128,eeeda76abf82fef285213de296ac253884476518fea2bd0724ba542db0ae8123,AI
21,part,AI_part03.bin,29360128,79973999dfc62edb3c9758833d64d1dc5218c75422bb44d7e0cc3a802189cdf7,AI
21,part,AI_part04.bin,8248341,12f5ca67f1cf858de5c364e011c10bae5a86abd7480b4180cb1cae8eba03157c,AI
1,short,Rewind_Part1_Casino.mp4,21440952,279a2c5d4728aa44c2c2fdb4d70f6c1a352d3d986ae193c9838747bf98679477,Rewind
1,short,Rewind_Part2_Month.mp4,18335976,3112583b7dbbcfe66bef37aab6a7c2e66d33d406752f983f911370d527ea7043,Rewind
1,short,Rewind_Part3_Year.mp4,16312539,147d6dabdf1a06999e3f16673b37caed1f619c3f3de6585235b3ccd0e4a9a745,Rewind
1,short,Rewind_Part4_Decade.mp4,17568991,6a39515b5d4ced61595d12c4594e8ef59a1da932d6884c2db7f8575eefbeda1c,Rewind
1,short,Rewind_Part5_Lifetime.mp4,17785533,380f2a75cd1121f9be6c7e25a7e37f940199a0ae2bbe4929299838c4abd01ac8,Rewind
2,short,Fortnite_Part1_1999.mp4,17315050,dfe493f20124e66376cfe852bc720d56b1c5fc3dc75c63766217fbe67dd73d75,Fortnite
2,short,Fortnite_Part2_Idea.mp4,18180234,93feedc75cb72565dfd040e3bf60142af707464bfc204ffc5c77123e92c0fab8,Fortnite
2,short,Fortnite_Part3_Money.mp4,16281659,55ffca4bb1459a2e2dd8e573b121dacc7aa7099dead4842167db771a94eb1bdc,Fortnite
2,short,Fortnite_Part4_Fans.mp4,17403221,8d20fd468b969cdb4ba2418a78c219ada1ca69e967eedd0e275a2966681b203f,Fortnite
2,short,Fortnite_Part5_Paradox.mp4,19507280,39cf8d54e74f3fbe2e82d133a45d853bec288c364f1f9abe7c199290704309a8,Fortnite
3,short,LoL_Part1_Battlefield.mp4,17296477,e343580fa23caf76bd370842c6a768459b5ba0f803ce1b355064f64e5b6d9fe6,LoL
3,short,LoL_Part2_Vision.mp4,17002752,d6cf35aec88e5fc7d45bbe3416f32f73ec2fdb06575df37b1c75c4a4a32fc5f2,LoL
3,short,LoL_Part3_Squad.mp4,16868606,7a8cc6683248b600e6036c41272dce97c8e045be4dc53b932e5883b3e21233b7,LoL
3,short,LoL_Part4_Siege.mp4,17493852,4a5c6978c785febb89bdbfcd452c98aeeb5b1674a5fd353fcdd329556c55275a,LoL
3,short,LoL_Part5_Paradox.mp4,18344046,53af67ce98f44496da71e065974fe26f8e10c50aeebdb156c2ce905aaa080218,LoL
4,short,Stocks_Part1_1929.mp4,18661373,f7dc90ac6fcdfd4723cf7813c6ddb482ed6129543f25f31cfdbc04b6eb23c318,Stocks
4,short,Stocks_Part2_Warning.mp4,17984877,db5d9b6ac222838c75e388348497fad677fa1311b560d4844a81d1e4cf15de22,Stocks
4,short,Stocks_Part3_Trade.mp4,17024204,75bbdd8771d71c942c355b8e8b8bf597b2ec89bce145d421255faa4a62db94c0,Stocks
4,short,Stocks_Part4_BlackThursday.mp4,17978245,27aa99290911082bcc6ebf70761ffd0b1b55b98dab4ba0bc6e857f5b9fcd1ddd,Stocks
4,short,Stocks_Part5_Paradox.mp4,19399476,d89966d34e2d0fa940879574c23ad230f3147e9298c71885b73f207d446a4d8e,Stocks
5,short,Crypto_Part1_2009.mp4,16823506,732805d13daa507fa0a1bb444f8352d5be9494d1508bde4748fb291a812b671c,Crypto
5,short,Crypto_Part2_Temptation.mp4,17115355,646a8967eb798f19f52b19926bcb77e5df61aabdb96486e1b526e38734965ca3,Crypto
5,short,Crypto_Part3_Founder.mp4,16318713,8335116a38c6e4162862e77d81e03c5b9578a2d9574a04d69d25e49be92e62a3,Crypto
5,short,Crypto_Part4_Pizza.mp4,17332618,5f1095b81895e628de3f95cff4db3565076782222bfc22a398f47718dc2e1b30,Crypto
5,short,Crypto_Part5_Paradox.mp4,18883762,a9d1ae15336cdc2af8115e7cc8068306036f892677fa414c3564781b4b211a2d,Crypto
6,short,Minecraft_Part1_Desert.mp4,17921448,eb4f8730f10cf7472a91445ea06b5d5501e51610af39f1c55cd6c7c37ae2c138,Minecraft
6,short,Minecraft_Part2_Interview.mp4,17222941,86382e79a1ec644580f62665233b43eaf48c98a752be3ebd3a09c3e540a0871d,Minecraft
6,short,Minecraft_Part3_Plan.mp4,16807967,7b3b648ed292bbc341ad22610349d2dd479c5e9d8b18a8387b048c993eb5ca3a,Minecraft
6,short,Minecraft_Part4_Problem.mp4,16517795,4edc945c8f82c8efdb8bb7eae76f2fee7bd8384569f5e469bf538d6168b7ab4e,Minecraft
6,short,Minecraft_Part5_Paradox.mp4,18338820,4a19982a060b59b9cb95ebdd94a6c3bf52335e5147290548678ead67aad8a5a0,Minecraft
7,short,Doctor_Part1_Vienna.mp4,17569247,7c2f1e89e01d9c110b0711c95372939f5e636fc404caa805e94b7b9a1af8f562,Doctor
7,short,Doctor_Part2_Semmelweis.mp4,17159180,021836d4c95949be65b5f62e2282b629a7f60abd34f7c5018a9a99e57db45cb6,Doctor
7,short,Doctor_Part3_Clue.mp4,16352390,773d8991513618f8f5dd12924a3ee3a37b2da28293ec01752fa1cc45e18aae4f,Doctor
7,short,Doctor_Part4_Rule.mp4,17552853,2201f14c1e6e7c807306fcc6023d65b060471c452acd86984b1b1bc940604e7a,Doctor
7,short,Doctor_Part5_Paradox.mp4,18354159,09b7b029e1c71ba6fd425e1cc064711cf26cc7c424e0dc32f869f8fa6d65e035,Doctor
8,short,NASA_Part1_Mission_Control.mp4,15998328,1ad6c7f93ffa4c48f173cad72551556aadbc3bfb088322a70d4eb05057668468,NASA
8,short,NASA_Part2_Computer.mp4,18927144,bb46518739ed58f7ef40ba023b449aa769576daa801ac0a55d0c01af899959d5,NASA
8,short,NASA_Part3_Alarm.mp4,16679868,aa4df4d5c713e1de2f4891cd0d1109008a23c8aea0b9d975e2bd1aae7ca7d122,NASA
8,short,NASA_Part4_Call.mp4,17031817,e29da1bcfc5c5e73b140281a091801eff5e200a4723d78ee4a394a59b3262f10,NASA
8,short,NASA_Part5_Paradox.mp4,17774382,82a9bd6e1a83671365180f2577d801194951d713883a7f5a6b4ed99c0a125931,NASA
9,short,Santa_Part1_Job.mp4,16415383,ff1499c36aa20529eccdff5e92195f7dd352bbc3690b8687d1614d8532387683,Santa
9,short,Santa_Part2_TimeTrick.mp4,18322905,6c44b7f144d70053a0ee05cd27cf7eaf046a9eb9c6d64d56d8adc07892877061,Santa
9,short,Santa_Part3_Weight.mp4,14994574,e2ed75d36a076eb1d5e5f52c1aa778e1b2d23cab8c25d4c6b5457adedcc4d71e,Santa
9,short,Santa_Part4_Speed.mp4,16115560,d614c46e4b874de3c662f1d6ed5bf5d1dd10fe767140016284db55c50b4ef716,Santa
9,short,Santa_Part5_Paradox.mp4,18288345,ac67c02721942e72aceb6d54e36b249d9bad0c6d0704d5522de0ef657f6adba2,Santa
10,short,NPC_Part1_Wake.mp4,17400390,5cbe236f0fd1ed9f7838f8c7ba204a729b97c2c745e7bfd10cf451d634e7625a,NPC
10,short,NPC_Part2_Glitch.mp4,15834007,1ffba0b4ee443d765db925f30b8273687bc8b88a39439bea195735a5ad84bf77,NPC
10,short,NPC_Part3_Script.mp4,15585894,b0fddb2b765716f20a2e2d9aeabdc4c4a6aa0b90c2d8c802f07a81cec506780b,NPC
10,short,NPC_Part4_Choice.mp4,16397621,b6d99cc03cc55be1ed779f52d5781c31b7c168b7bbad486eea91cd596df8086e,NPC
10,short,NPC_Part5_Free.mp4,16799405,461df262938751bbedd84cab1b1e14cd7a6a3c0de94495d8e4e8c257d5e64d45,NPC
12,short,Born20k_Part1_Ice.mp4,10881025,b4e3932821de52304dfa88f1fd3b7ff78f5b9f194a849b93ceac7530badeffbd,Born20k
12,short,Born20k_Part2_Fire.mp4,9901654,343de41dccde472a9f625b76d04d5e4663b2b8f7d591c2aaac8e3d9fbb6ce0a4,Born20k
12,short,Born20k_Part3_Hunt.mp4,8568053,94d194b6fafec92a63ad7777422b554a2e0f1344aff56a6df9148763119d328c,Born20k
12,short,Born20k_Part4_Winter.mp4,10247869,e855989a521efeb0f13bdf32b7df47f72111d414beba06a57ef5353ab55b4b33,Born20k
12,short,Born20k_Part5_Mark.mp4,11052616,229a50d526a0ec41b24d2d26e7413602d1a1e4944dd15ddf0f596be82de5334d,Born20k
13,short,Viking_Part1_Fjord.mp4,12276449,ac86dad82781144b7aba98f962f392491fbfa15a0fbe21ceca0bc866aa8b5343,Viking
13,short,Viking_Part2_Sea.mp4,13197234,c54d07a8587d3dcbe11a2f28bf33a72b0fce05c2cbecee17f3297671677020ab,Viking
13,short,Viking_Part3_Raid.mp4,14962293,e09e329a4fe1ec31ba2250a38717ea530ae4c1034ecb4a11b52093c7ff327c05,Viking
13,short,Viking_Part4_Silver.mp4,14317952,820574543f6cec4028860b49243c2a0d288106f4c7bfcb31ddc714d25f4f1fdd,Viking
13,short,Viking_Part5_Name.mp4,11016795,4ee1733eaa6b60d6d22685952b60d4bba6d4dc96f19f63d56d403917d3353ead,Viking
14,short,Plague_Part1_Village.mp4,11464902,ea1a3edfbaaa0b9f8345dede973e84a39b2b76366c826b7f226c31daf4e876c8,Black Death
14,short,Plague_Part2_Plough.mp4,12738264,2a3bf11f0218222bd8d5576ca270ad7a65ee0ca1514b6a5e23b372ebd2f8ffb2,Black Death
14,short,Plague_Part3_Ships.mp4,13929157,86432a8aff16450dd34a29c5b0e82b885210406e65e9d31227996373bd0ca751,Black Death
14,short,Plague_Part4_Empty.mp4,11887231,21316fdbedfa128cceffd0f19210a161722ee557d4ef676835e4cf2ce6bbbffc,Black Death
14,short,Plague_Part5_After.mp4,13307575,303ffb833d2c8d005b7a41c6084a4977ed4cf5769e263aeb46107ae908f2c9bb,Black Death
15,short,Rome_Part1_Slave.mp4,11812453,b091a5ca92da6f486bb3249ca2b9009975861371cb59af1cd4cedcb04d5bf8ee,Rome
15,short,Rome_Part2_Sold.mp4,11758132,129def20e763b60d8a90451b4f98bc740ffb138a4ae1fe3f3988d6680076e891,Rome
15,short,Rome_Part3_Training.mp4,11796968,e6f0cca59cdd1597aeecea8056fe6cc76280f1dfc8ca03532b8a6f46cf01f6ce,Rome
15,short,Rome_Part4_Arena.mp4,12733947,c86334825bd040e60a6a65bc913336b5ab9c4c353ccfc6ec12e2399666ba701d,Rome
15,short,Rome_Part5_Free.mp4,13147114,fc0052a06cdb78a6a4c0c6a09d97e8755bf63a848fa4a54cec33b674bdc2691b,Rome
16,short,Samurai_Part1_Warrior.mp4,10591190,c988d7fd4496f28f7b2ffcbf2bfa716a40fd84078e0a28f62cedb133ea5e7d18,Samurai
16,short,Samurai_Part2_Training.mp4,13479980,b178d5b702cede09d2be09e2b756a1d470993cda0f0caaad3fabf9cfaf9a686b,Samurai
16,short,Samurai_Part3_Battle.mp4,15966627,4f5dafa614cf5f83ef1cc3160c875361fec1f5b994d31f8afa6668f77e14377e,Samurai
16,short,Samurai_Part4_Loyalty.mp4,14321984,aad2e91a32d6f1a1f34ce50ab0f0d5c1f795aea2de6f12da7475a0f664d00a08,Samurai
16,short,Samurai_Part5_Peace.mp4,13077934,1f17e50c86e037cd69ba972ccc5c15b0a07c296c263dc95dfb98eeb5cc8d0217,Samurai
17,short,Pharaoh_Part1_Palace.mp4,12396162,da4597366900eeed146a268efdfb182df66844b57041cecce6eaae6861fc4ee5,Pharaoh
17,short,Pharaoh_Part2_School.mp4,13927745,80c01e4f14cc1f91c1aa6809cef443ecaf273ac46d45c90396552e39cb211195,Pharaoh
17,short,Pharaoh_Part3_Peace.mp4,13340235,2255a1d691ea9c95c5a23eb4935ab46e256cc735e150b6db4b5ef809dbc5e2b3,Pharaoh
17,short,Pharaoh_Part4_Temple.mp4,13161788,0424720950b55aec51530a70712b8a5b02010a8e62a2620b60c541607d115697,Pharaoh
17,short,Pharaoh_Part5_Mark.mp4,14346170,797ff0ea38a1edd609016389eb976adfb71ee867096736d5346b1075cf619413,Pharaoh
18,short,NPC_Part1_Spawn.mp4,12862825,db8a633d77410b16da3eb0846097015228bd255febd80cedaec288eac3d11f75,NPC 2
18,short,NPC_Part2_Loop.mp4,11491670,fde82e7d595479555e059ea55f26b67adce3b92d7bba082a82ad28eb4d967b69,NPC 2
18,short,NPC_Part3_Player.mp4,12649384,1a17f8934cc90fa70ef9f583bd0b1001967670e1c5c658c52fb49c1e558681ef,NPC 2
18,short,NPC_Part4_Glitch.mp4,12585697,348fe1f46e2601358358f985e6153857a6e2033fea4e710b859a6bb5f7985c04,NPC 2
18,short,NPC_Part5_Patch.mp4,9975409,2c613b97462dce57ef1f3567cf9d1806edd218972e2cceb47c2056cfffafd28a,NPC 2
19,short,Cube_Part1_Night.mp4,11459103,e544f081ee5763474007bab0d1f7898243788f20ba618552fd4f36cddc4335ce,Cube
19,short,Cube_Part2_Mine.mp4,11649654,5bbaad74ca6f24c757b71bc8aa994db7471e57918b076b61e9fa8a383d3b0093,Cube
19,short,Cube_Part3_Siege.mp4,10113431,d708d83749eb88269b6e8d2729c26e191e1c796d98f8ffc7b7b85538e26c1fba,Cube
19,short,Cube_Part4_Village.mp4,8850992,debc93a92bdf2d76a89ec7b684b9c24f62a4cef4b8c0f03d229bf36f9f092e17,Cube
19,short,Cube_Part5_End.mp4,11019186,809890e6d3e4533d22e8214d782d0c4bd6cd47fb7d587e4c6c61f520f92d6e6f,Cube
20,short,LastHuman_Part1_City.mp4,10542594,88026b2a1ffdd45d19028de6fdcc66ad778ea8534c01a0a3d91ce436fa737f49,Last Human
20,short,LastHuman_Part2_Archive.mp4,10806998,1199b8c46e872876ea5347738bce2401a85db598cf1a6ba5ec79890ae35fe6ba,Last Human
20,short,LastHuman_Part3_Wild.mp4,13125415,6af845679de75b2b717b3dae6b90a1f89a3efd7376eea0a9b3b8b311c7825a44,Last Human
20,short,LastHuman_Part4_Signal.mp4,7853503,dc5c034fe339db8f15711df2985843d182afe5814e184845ae596b75719b287c,Last Human
20,short,LastHuman_Part5_Return.mp4,11669222,a32d53b904561fbdb43142f6e1dbe60943224bdda4e0c871eb2507a813d60eb8,Last Human
21,short,AI_Part1_Boot.mp4,10836764,704076648c73fd02129b8ecd6e95ab97579def8e0a242958ffe38965a7c8c272,AI
21,short,AI_Part2_Learning.mp4,10895332,1e11e9487393018fad611ef89d124edbf6200540e04f1f5547a761bdc9d53785,AI
21,short,AI_Part3_Hello.mp4,10892343,4d0b4ce34959d2e22147a4c598095cc0891a53ab0b11c0783456468c7e7c0314,AI
21,short,AI_Part4_Update.mp4,8246665,078190223e9019afe3647a99b77c76683c6d5dd6072d7c890aeb2866b6d67b02,AI
21,short,AI_Part5_Archive.mp4,10061873,5d349a6e6d528861fb9e0c8ccfef4b06b21081d745ca675a9e43b03b46077428,AI
1,video,S1_Rewind_LONGFORM_1080p.mp4,187054785,d5915e1f8b90e968659d58635f3a5697dfef46178fb9961d16fb5de810029890,Rewind
2,video,S2_Fortnite_LONGFORM_1080p.mp4,173471214,5e021ef58dd78b10d3702a97669b5f370b1d5df8d4343351af8f16939c62eb92,Fortnite
3,video,S3_LoL_LONGFORM_1080p.mp4,186399976,42ee5a1cef6ea431bdb5796eb3424451f46937f8fe1b6732d93389cc7c0e44bb,LoL
4,video,S4_Stocks_LONGFORM_1080p.mp4,202907693,32f8ac69b122ba3e54649a8587458dd68edb52d20db411f769c4f6de8a0dcf1a,Stocks
5,video,S5_Crypto_LONGFORM_1080p.mp4,196724098,fb1ead3e984e3e71f62fb10e7cd3892010d72282be25a9c482e2b3a24490e6bc,Crypto
6,video,S6_Minecraft_LONGFORM_1080p.mp4,186369715,e67d8840701092e36ab2d5640c788b0c69c4d6636438d91b9b3397e283003be5,Minecraft
7,video,S7_Doctor_LONGFORM_1080p.mp4,199930366,47407a399089f4eda331bd8db3cfa73b32d81a84eaaa2b409940b81669eed5b9,Doctor
8,video,S8_NASA_LONGFORM_1080p.mp4,191551896,fee31563c7324fd23d76402c8c3bdd9acb688408cc01aeae980985ada26fce61,NASA
9,video,S9_Santa_LONGFORM_1080p.mp4,176789655,ba4c77817c8d9864807d9a8dc905bdfa5938a8d35541d1dfe38f768e49ef8d17,Santa
10,video,NPC_LONGFORM.mp4,184147249,040fab6ed9c8566692154d1d9388cf45d9dbd5dda83af58932c67d3c2dc54ce1,NPC
11,video,S11_Interactive_1080p.mp4,315430553,cd4efe771194c41ad9c58a1368715809c08902ef29b6910c18c334238ae81cb6,Interactive
12,video,Born20k_Long.mp4,194566506,3770a534d07c998f19b5c7323f095e80a4dde26cdd35740a992d4cf3cebe0aad,Born20k
13,video,Viking_Long.mp4,183040007,152eee4c8d99365098ea84da7ec7f6b7e5fc6b8cc3799f648473b783eb6e0ebd,Viking
14,video,Plague_Long.mp4,173633515,f1c4514ee37e5367df5ccc3952c312609b681125dac6f872a9fdbddd67da2a81,Black Death
15,video,Rome_Long.mp4,173267339,a3e80c74d1b9f89360a3e55d15d775e199568f0e0b3dc7065dbd73a81b74ab74,Rome
16,video,Samurai_Long.mp4,165065975,48c406673077a9aff18eb3a150662db5d674bdbeff625ed25bc74ac043a9af14,Samurai
17,video,Pharaoh_Long.mp4,176610306,49d89f0f2e9ae4e5b6384be91bc72235a2ac12db80364d2dcc6158cb2325537b,Pharaoh
18,video,NPC_Long.mp4,159721878,ceac577323dc1f7b88a534f186fc142e857038f7e905e30793f4959acdc7097a,NPC 2
19,video,Cube.mp4,155955378,fa1ac37bbb13ab196c1cd0db2a3faa424de6714e549884b6f9c0d332e2dfeb2d,Cube
20,video,LastHuman.mp4,141976345,2c438568ca2dfc151bcf3a8d451c5a2203bc8ef5a982ad2a51589f5d791f22c6,Last Human
21,video,AI.mp4,125688853,0391a3e5c587752365abe216d476b93edaaf701cbad62a3e5cfae8ca69ec0bfa,AI
'@

$manifest = New-Object System.Collections.Generic.List[object]
foreach ($line in ($manifestText -split "`r?`n")) {
  if ($line.Trim() -eq '') { continue }
  $p = $line.Split(',')
  $manifest.Add([pscustomobject]@{ Series = [int]$p[0]; Kind = $p[1]; Name = $p[2]; Size = [int64]$p[3]; Hash = $p[4]; Title = $p[5] })
}
if ($Series -and $Series.Count -gt 0) {
  $keep = New-Object System.Collections.Generic.List[object]
  foreach ($m in $manifest) { if ($Series -contains $m.Series) { $keep.Add($m) } }
  $manifest = $keep
}

$dupDir = Join-Path $Folder '_Duplicates'
$badDir = Join-Path $Folder '_Corrupt'
$thumbDir = Join-Path $Folder 'Thumbnails'

function Get-Clean([string]$n) {
  $c = $n -replace '\s*\(\d+\)(?=\.[^.]+$)', ''
  $c = $c -replace '\s*-\s*Copy(?:\s*\(\d+\))?(?=\.[^.]+$)', ''
  return $c
}
function Test-Under([string]$path, [string]$root) { return $path.StartsWith($root + $sep, [System.StringComparison]::OrdinalIgnoreCase) }
function Get-Target($m) {
  $sd = ('S{0:00} {1}' -f $m.Series, $m.Title)
  $sub = 'Long-form parts'
  if ($m.Kind -eq 'short') { $sub = 'Shorts' }
  if ($m.Kind -eq 'video') { $sub = 'Long-form video' }
  return (Join-Path (Join-Path $Folder $sd) $sub)
}
function Get-Unique([string]$path) {
  if (-not (Test-Path -LiteralPath $path)) { return $path }
  $d = Split-Path $path -Parent; $b = [System.IO.Path]::GetFileNameWithoutExtension($path); $e = [System.IO.Path]::GetExtension($path)
  $i = 1
  while ($true) { $c = Join-Path $d ("{0} ({1}){2}" -f $b, $i, $e); if (-not (Test-Path -LiteralPath $c)) { return $c }; $i++ }
}
$hashCache = @{}
function Test-Good($f, $m) {
  if ($f.Length -ne $m.Size) { return $false }
  if ($Quick) { return $true }
  $k = $f.FullName + '|' + $f.Length + '|' + $f.LastWriteTimeUtc.Ticks
  if (-not $hashCache.ContainsKey($k)) {
    Write-Host ("    checking {0} ..." -f $f.Name) -ForegroundColor DarkGray
    $hashCache[$k] = (Get-FileHash -LiteralPath $f.FullName -Algorithm SHA256).Hash.ToLower()
  }
  return ($hashCache[$k] -eq $m.Hash)
}

# ---------------------------------------------------------------- 1. SCAN
Write-Host ""
Write-Host "1/5  Scanning $Folder ..." -ForegroundColor Cyan
$all = @(Get-ChildItem -LiteralPath $Folder -Recurse -File -ErrorAction SilentlyContinue)
$found = @{}
$partial = New-Object System.Collections.Generic.List[object]
$thumbs = New-Object System.Collections.Generic.List[object]
foreach ($f in $all) {
  if (Test-Under $f.FullName $dupDir) { continue }
  if (Test-Under $f.FullName $badDir) { continue }
  if ($f.Name -match '\.(crdownload|part|tmp|download)$' -and $f.Name -notmatch '\.mp4\.tmp$') { $partial.Add($f); continue }
  if ($f.Name -match '^thumb_.*\.png$' -and -not (Test-Under $f.FullName $thumbDir)) { $thumbs.Add($f); continue }
  $k = (Get-Clean $f.Name).ToLower()
  if (-not $found.ContainsKey($k)) { $found[$k] = New-Object System.Collections.Generic.List[object] }
  $found[$k].Add($f)
}
Write-Host ("     {0} file(s) found." -f $all.Count)

# ---------------------------------------------------------------- 2. CHECK
Write-Host ""
$mode = 'size + SHA-256'
if ($Quick) { $mode = 'size only' }
Write-Host "2/5  Checking files ($mode) ..." -ForegroundColor Cyan
$entries = New-Object System.Collections.Generic.List[object]
foreach ($m in $manifest) {
  $k = $m.Name.ToLower()
  $good = $null; $others = @()
  $tdir = Get-Target $m
  $cands = @()
  if ($found.ContainsKey($k)) { $cands = @($found[$k] | Sort-Object { if ($_.DirectoryName -ieq $tdir) { 0 } else { 1 } }) }
  $goodList = @(); $badList = @()
  foreach ($c in $cands) { if (Test-Good $c $m) { $goodList += $c } else { $badList += $c } }
  $status = 'MISSING'
  if ($goodList.Count -gt 0) { $status = 'OK'; $good = $goodList[0] }
  elseif ($badList.Count -gt 0) { $status = 'CORRUPT' }
  $entries.Add([pscustomobject]@{ M = $m; Status = $status; Good = $good; ExtraGood = @($goodList | Select-Object -Skip 1); Bad = $badList; Final = $null })
}

# ---------------------------------------------------------------- 3. PLAN (tidy)
$plan = New-Object System.Collections.Generic.List[object]
foreach ($e in $entries) {
  $tdir = Get-Target $e.M
  if ($e.Good) {
    $e.Final = $e.Good.FullName
    if ($e.Good.DirectoryName -ine $tdir) {
      $cleanName = Get-Clean $e.Good.Name
      $plan.Add([pscustomobject]@{ From = $e.Good.FullName; To = (Join-Path $tdir $cleanName); Kind = 'tidy'; Entry = $e })
    }
  }
  foreach ($x in $e.ExtraGood) { $plan.Add([pscustomobject]@{ From = $x.FullName; To = (Join-Path $dupDir $x.Name); Kind = 'duplicate'; Entry = $null }) }
  foreach ($x in $e.Bad)       { $plan.Add([pscustomobject]@{ From = $x.FullName; To = (Join-Path $badDir $x.Name); Kind = 'corrupt'; Entry = $null }) }
}
$thumbHashes = @{}
foreach ($t in $thumbs) {
  $dest = $thumbDir
  if ($t.Name -match '_v1\.png$' -or $t.Name -match '^thumb_ThumbS\d+\.png$') { $dest = Join-Path $thumbDir 'Extras' }
  $target = Join-Path $dest $t.Name
  $kind = 'thumbnail'
  $h = (Get-FileHash -LiteralPath $t.FullName -Algorithm SHA256).Hash
  $key = $target.ToLower()
  if ($thumbHashes.ContainsKey($key)) {
    if ($thumbHashes[$key] -eq $h) { $target = Join-Path $dupDir $t.Name; $kind = 'duplicate' }
  } elseif (Test-Path -LiteralPath $target) {
    $eh = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
    $thumbHashes[$key] = $eh
    if ($eh -eq $h) { $target = Join-Path $dupDir $t.Name; $kind = 'duplicate' }
  } else { $thumbHashes[$key] = $h }
  $plan.Add([pscustomobject]@{ From = $t.FullName; To = $target; Kind = $kind; Entry = $null })
}
# copies like "thumb_X (1).png" inside Thumbnails that are identical to thumb_X.png -> _Duplicates
if (Test-Path -LiteralPath $thumbDir) {
  foreach ($c in @(Get-ChildItem -LiteralPath $thumbDir -Recurse -File -Filter '*).png' -ErrorAction SilentlyContinue)) {
    $bp = Join-Path $c.DirectoryName (Get-Clean $c.Name)
    if ((Test-Path -LiteralPath $bp) -and ($bp -ine $c.FullName)) {
      if ((Get-FileHash -LiteralPath $c.FullName -Algorithm SHA256).Hash -eq (Get-FileHash -LiteralPath $bp -Algorithm SHA256).Hash) {
        $plan.Add([pscustomobject]@{ From = $c.FullName; To = (Join-Path $dupDir $c.Name); Kind = 'duplicate'; Entry = $null })
      }
    }
  }
}

# merge plan (what can be joined)
$mergeJobs = New-Object System.Collections.Generic.List[object]
$seriesList = @($manifest | Select-Object -ExpandProperty Series -Unique | Sort-Object)
foreach ($s in $seriesList) {
  $v = $entries | Where-Object { $_.M.Series -eq $s -and $_.M.Kind -eq 'video' } | Select-Object -First 1
  $ps = @($entries | Where-Object { $_.M.Series -eq $s -and $_.M.Kind -eq 'part' })
  if (-not $v) { continue }
  $okParts = @($ps | Where-Object { $_.Status -eq 'OK' })
  $state = ''
  if ($v.Status -eq 'OK') { $state = 'ALREADY MERGED' }
  elseif ($ps.Count -gt 0 -and $okParts.Count -eq $ps.Count) { $state = 'MERGE' }
  else { $state = 'INCOMPLETE' }
  $mergeJobs.Add([pscustomobject]@{ Series = $s; Video = $v; Parts = $ps; State = $state })
}

Write-Host ""
Write-Host "3/5  Plan" -ForegroundColor Cyan
if ($plan.Count -eq 0) { Write-Host "     Nothing to move, everything is already in the right place." -ForegroundColor Green }
else {
  Write-Host ("     {0} file(s) to move:" -f $plan.Count) -ForegroundColor Yellow
  foreach ($g in ($plan | Group-Object Kind)) { Write-Host ("       {0,-10} {1}" -f $g.Name, $g.Count) }
}
foreach ($j in $mergeJobs) {
  if ($j.State -eq 'MERGE') { Write-Host ("     S{0:00}: will merge {1} parts into {2}" -f $j.Series, $j.Parts.Count, $j.Video.M.Name) -ForegroundColor Yellow }
}
if ($DryRun) { Write-Host "     (dry run: nothing will be changed)" -ForegroundColor DarkYellow }

$report = New-Object System.Collections.Generic.List[string]
$todo = New-Object System.Collections.Generic.List[string]
$report.Add("Paradox Reels - fix everything report")
$report.Add("Date:   " + (Get-Date -Format 'yyyy-MM-dd HH:mm'))
$report.Add("Folder: $Folder")
$report.Add("Check:  $mode" + $(if ($DryRun) { '   (DRY RUN, nothing changed)' } else { '' }))
$report.Add("")

$doIt = $true
if ($DryRun) { $doIt = $false }
elseif (($plan.Count -gt 0 -or ($mergeJobs | Where-Object { $_.State -eq 'MERGE' })) -and -not $Yes) {
  Write-Host ""
  $a = Read-Host "     Type Y and press Enter to do this now (anything else cancels)"
  if ($a -notin @('Y', 'y')) { $doIt = $false; Write-Host "     Cancelled. Nothing was changed." -ForegroundColor Yellow; $report.Add("CANCELLED by user, nothing was changed."); $report.Add("") }
}

# ---------------------------------------------------------------- 4. TIDY + MERGE
Write-Host ""
Write-Host "4/5  Tidy and merge ..." -ForegroundColor Cyan
$moved = 0; $moveFailed = 0
if ($doIt) {
  foreach ($p in $plan) {
    try {
      $dir = Split-Path $p.To -Parent
      if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
      $dest = Get-Unique $p.To
      Move-Item -LiteralPath $p.From -Destination $dest -ErrorAction Stop
      $moved++
      if ($p.Entry) { $p.Entry.Final = $dest }
      $report.Add(("MOVED [{0}]  {1}  ->  {2}" -f $p.Kind, $p.From, $dest))
    } catch {
      $moveFailed++
      $report.Add(("FAILED to move  {0}  ({1})" -f $p.From, $_.Exception.Message))
    }
  }
  Write-Host ("     moved {0}, failed {1}" -f $moved, $moveFailed)
  if ($moved -gt 0 -or $moveFailed -gt 0) { $report.Add("") }
}

$ffprobe = Get-Command ffprobe -ErrorAction SilentlyContinue
$results = @{}
foreach ($j in $mergeJobs) {
  $s = $j.Series; $v = $j.Video; $label = ('S{0:00} {1}' -f $s, $v.M.Title)
  if ($j.State -eq 'ALREADY MERGED') { $results[$s] = 'merged video OK (checked)'; continue }
  if ($j.State -eq 'INCOMPLETE') {
    $bad = @($j.Parts | Where-Object { $_.Status -ne 'OK' })
    $results[$s] = ("cannot merge: {0} part(s) missing or damaged" -f $bad.Count)
    foreach ($b in $bad) { $todo.Add($b.M.Name) }
    continue
  }
  # State = MERGE
  if (-not $doIt) { $results[$s] = 'ready to merge (not done: dry run or cancelled)'; continue }
  $vdir = Get-Target $v.M
  if (-not (Test-Path -LiteralPath $vdir)) { New-Item -ItemType Directory -Path $vdir -Force | Out-Null }
  $out = Join-Path $vdir $v.M.Name
  $tmp = $out + '.tmp'
  Write-Host ("     merging {0} ..." -f $label)
  try {
    $ordered = @($j.Parts | Sort-Object { [int]([regex]::Match($_.M.Name, 'part(\d+)\.bin$').Groups[1].Value) })
    $buf = New-Object byte[] 4194304
    $o = [System.IO.File]::Create($tmp)
    try {
      foreach ($pt in $ordered) {
        $src = $pt.Final; if (-not $src) { $src = $pt.Good.FullName }
        $i = [System.IO.File]::OpenRead($src)
        try { while (($n = $i.Read($buf, 0, $buf.Length)) -gt 0) { $o.Write($buf, 0, $n) } } finally { $i.Close() }
      }
    } finally { $o.Close() }
    $tf = Get-Item -LiteralPath $tmp
    $ok = ($tf.Length -eq $v.M.Size)
    if ($ok -and -not $Quick) { $ok = ((Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash.ToLower() -eq $v.M.Hash) }
    if ($ok) {
      $final = Get-Unique $out
      Move-Item -LiteralPath $tmp -Destination $final -ErrorAction Stop
      $results[$s] = 'MERGED and verified'
      $report.Add(("MERGED  {0}  ({1} parts)  ->  {2}" -f $label, $ordered.Count, $final))
      if ($ffprobe) {
        $dur = & ffprobe -v error -show_entries format=duration -of csv=p=0 $final 2>&1
        $report.Add(("        ffprobe duration: {0} s" -f ($dur | Select-Object -First 1)))
      }
    } else {
      Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
      $results[$s] = 'merge FAILED the check (parts may still be damaged), try downloading the parts again'
      $report.Add(("MERGE FAILED CHECK  {0}: result did not match the original (size {1}, expected {2})" -f $label, $tf.Length, $v.M.Size))
      foreach ($pt in $j.Parts) { $todo.Add($pt.M.Name) }
    }
  } catch {
    Remove-Item -LiteralPath $tmp -Force -ErrorAction SilentlyContinue
    $results[$s] = 'merge error: ' + $_.Exception.Message
    $report.Add(("MERGE ERROR  {0}: {1}" -f $label, $_.Exception.Message))
  }
}
$report.Add("")

# ---------------------------------------------------------------- 5. REPORT
Write-Host ""
Write-Host "5/5  Result" -ForegroundColor Cyan
$shortProblems = 0
$report.Add("==== PER SERIES ====")
foreach ($s in $seriesList) {
  $ps = @($entries | Where-Object { $_.M.Series -eq $s -and $_.M.Kind -eq 'part' })
  $sh = @($entries | Where-Object { $_.M.Series -eq $s -and $_.M.Kind -eq 'short' })
  $pOk = @($ps | Where-Object { $_.Status -eq 'OK' }).Count
  $sOk = @($sh | Where-Object { $_.Status -eq 'OK' }).Count
  $title = ($entries | Where-Object { $_.M.Series -eq $s } | Select-Object -First 1).M.Title
  $res = $results[$s]; if (-not $res) { $res = '-' }
  $line = ("S{0:00} {1,-12} parts {2}/{3}   shorts {4}/{5}   long-form video: {6}" -f $s, $title, $pOk, $ps.Count, $sOk, $sh.Count, $res)
  $report.Add($line)
  $color = 'Green'
  if ($pOk -ne $ps.Count -or $sOk -ne $sh.Count) { $color = 'Yellow' }
  if ($res -like '*FAILED*' -or $res -like '*error*') { $color = 'Red' }
  Write-Host ("     " + $line) -ForegroundColor $color
  foreach ($x in ($ps + $sh)) {
    if ($x.Status -ne 'OK') {
      $note = 'MISSING'
      if ($x.Status -eq 'CORRUPT') { $note = 'CORRUPT (wrong size or damaged)' }
      $report.Add(("     {0}  {1}" -f $note, $x.M.Name))
      $todo.Add($x.M.Name)
      if ($x.M.Kind -eq 'short') { $shortProblems++ }
    }
  }
}
$report.Add("")
if ($partial.Count -gt 0) {
  $report.Add("==== Unfinished browser downloads (download again) ====")
  foreach ($x in $partial) { $report.Add("  " + $x.FullName) }
  $report.Add("")
}
$uniqTodo = @($todo | Sort-Object -Unique)
$report.Add("==== DOWNLOAD AGAIN: {0} file(s) ====" -f $uniqTodo.Count)
foreach ($t in $uniqTodo) { $report.Add("  " + $t) }

$reportPath = Join-Path $Folder 'FIX_REPORT.txt'
$todoPath = Join-Path $Folder 'DOWNLOAD_AGAIN.txt'
try { $report | Set-Content -LiteralPath $reportPath -Encoding UTF8 } catch { Write-Host "Could not write report: $($_.Exception.Message)" -ForegroundColor Red }
if ($uniqTodo.Count -gt 0) { try { $uniqTodo | Set-Content -LiteralPath $todoPath -Encoding UTF8 } catch { } }
elseif (Test-Path -LiteralPath $todoPath) { Remove-Item -LiteralPath $todoPath -Force -ErrorAction SilentlyContinue }

Write-Host ""
if ($uniqTodo.Count -eq 0) { Write-Host "Everything checked is complete and correct." -ForegroundColor Green }
else {
  Write-Host ("{0} file(s) must be downloaded again:" -f $uniqTodo.Count) -ForegroundColor Yellow
  foreach ($t in $uniqTodo) { Write-Host "   $t" -ForegroundColor Yellow }
}
Write-Host ""
Write-Host "Report:  $reportPath" -ForegroundColor Cyan
if ($uniqTodo.Count -gt 0) { Write-Host "To-do:   $todoPath" -ForegroundColor Cyan }
Write-Host "Run this script again after downloading the missing files: it will merge them too."
Write-Host ""
if (-not $NoPause) { Read-Host "Press Enter to close" | Out-Null }
