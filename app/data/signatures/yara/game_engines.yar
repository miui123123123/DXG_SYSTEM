rule Unity_Engine {
    meta: description = "Unity game"
    strings: $a = "UnityPlayer.dll" $b = "UnityEngine"
    condition: 2 of them
}
rule Unreal_Engine {
    meta: description = "Unreal game"
    strings: $a = "UnrealEngine" $b = "UE4" $c = "UE5"
    condition: 2 of them
}
