<template>
  <div ref="panelRef" class="character-panel">
    <div
      v-for="char in characters"
      :key="char.id"
      class="character-wrap"
      :style="getWrapStyle(char)"
    >
      <div
        class="character-body"
        :class="{ turning: mode === 'HIDING' }"
        :style="getBodyStyle(char)"
      >
        <div class="face-area" :style="getFaceStyle()">
          <svg class="eyes" :viewBox="`0 0 ${char.eyeViewW} ${char.eyeViewH}`">
            <g class="eye-group">
              <circle
                v-for="(eye, i) in char.eyes"
                :key="i"
                :cx="eye.cx"
                cy="20"
                :r="eye.r"
                fill="#ffffff"
              />
              <circle
                v-for="(eye, i) in char.eyes"
                :key="`p-${i}`"
                :cx="eye.cx"
                cy="20"
                :r="eye.r * 0.55"
                fill="#1f2937"
                :style="getPupilStyle(char)"
              />
            </g>
          </svg>
        </div>

        <div
          v-if="char.mouthWidth"
          class="mouth"
          :style="getMouthStyle(char)"
        ></div>

        <div
          v-if="char.antenna"
          class="antenna"
          :style="char.antennaStyle"
        ></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'

type FieldMode = 'DEFAULT' | 'LOOKING' | 'HIDING'

interface Character {
  id: string
  color: string
  width: number
  height: number
  baseX: number
  bottomOffset: number
  zIndex: number
  maxRotate: number
  maxRotateIdle: number
  maxEyeMove: number
  eyes: { cx: number; r: number }[]
  eyeViewW: number
  eyeViewH: number
  mouthY: number
  mouthWidth: number
  borderRadius?: string
  antenna?: boolean
  antennaStyle?: Record<string, string>
}

const props = defineProps<{
  focusedField: 'username' | 'password' | null
}>()

const panelRef = ref<HTMLElement | null>(null)
const mouse = reactive({ dx: 0, dy: 0 })

const mode = computed<FieldMode>(() => {
  if (props.focusedField === 'password') return 'HIDING'
  if (props.focusedField === 'username') return 'LOOKING'
  return 'DEFAULT'
})

const panelMaxDist = 320

const characters: Character[] = [
  {
    id: 'purple',
    color: '#7c3aed',
    width: 110,
    height: 340,
    baseX: 100,
    bottomOffset: 80,
    zIndex: 1,
    maxRotate: 14,
    maxRotateIdle: 5,
    maxEyeMove: 12,
    eyes: [{ cx: 40, r: 14 }, { cx: 80, r: 14 }],
    eyeViewW: 120,
    eyeViewH: 40,
    mouthY: 200,
    mouthWidth: 22,
    borderRadius: '12px',
    antenna: true,
    antennaStyle: {
      position: 'absolute',
      top: '-28px',
      left: '48%',
      width: '8px',
      height: '32px',
      background: '#7c3aed',
      borderRadius: '4px',
    },
  },
  {
    id: 'black',
    color: '#1f2937',
    width: 80,
    height: 290,
    baseX: 210,
    bottomOffset: 80,
    zIndex: 2,
    maxRotate: 11,
    maxRotateIdle: 4,
    maxEyeMove: 10,
    eyes: [{ cx: 32, r: 12 }, { cx: 68, r: 12 }],
    eyeViewW: 100,
    eyeViewH: 40,
    mouthY: 0,
    mouthWidth: 0,
    borderRadius: '28px 28px 8px 8px',
  },
  {
    id: 'yellow',
    color: '#eab308',
    width: 95,
    height: 248,
    baseX: 330,
    bottomOffset: 80,
    zIndex: 3,
    maxRotate: 8,
    maxRotateIdle: 3,
    maxEyeMove: 9,
    eyes: [{ cx: 35, r: 14 }, { cx: 75, r: 10 }],
    eyeViewW: 100,
    eyeViewH: 40,
    mouthY: 155,
    mouthWidth: 24,
    borderRadius: '14px',
  },
  {
    id: 'orange',
    color: '#f97316',
    width: 190,
    height: 95,
    baseX: 140,
    bottomOffset: 80,
    zIndex: 4,
    maxRotate: 6,
    maxRotateIdle: 2,
    maxEyeMove: 7,
    eyes: [{ cx: 40, r: 14 }, { cx: 140, r: 14 }],
    eyeViewW: 180,
    eyeViewH: 40,
    mouthY: 55,
    mouthWidth: 35,
    borderRadius: '50% 50% 0 0',
  },
]

function clamp(v: number, min: number, max: number) {
  return Math.max(min, Math.min(max, v))
}

function getWrapStyle(char: Character) {
  return {
    left: `${char.baseX}px`,
    bottom: `${char.bottomOffset}px`,
    width: `${char.width}px`,
    height: `${char.height}px`,
    zIndex: String(char.zIndex),
  }
}

function getBodyStyle(char: Character) {
  let angle = 0

  if (mode.value === 'HIDING') {
    angle = clamp(mouse.dx / 50, -3, 3)
  } else if (mode.value === 'LOOKING') {
    angle = clamp(mouse.dx / panelMaxDist * char.maxRotate, -char.maxRotate, char.maxRotate)
  } else {
    angle = clamp(mouse.dx / panelMaxDist * char.maxRotateIdle, -char.maxRotateIdle, char.maxRotateIdle)
  }

  return {
    width: `${char.width}px`,
    height: `${char.height}px`,
    background: char.color,
    borderRadius: char.borderRadius || '12px',
    transform: `skewX(${-angle}deg)`,
    transformOrigin: 'bottom center',
    transition: 'transform 0.25s ease-out',
  }
}

function getFaceStyle() {
  if (mode.value === 'HIDING') {
    return {
      transform: 'translateX(-30px)',
      transition: 'transform 0.3s ease-out',
    }
  }
  return {}
}

function getPupilStyle(char: Character) {
  if (mode.value === 'HIDING') {
    return {
      transform: 'translate(-4px, -2px)',
      transformOrigin: 'center',
    }
  }

  const len = Math.sqrt(mouse.dx * mouse.dx + mouse.dy * mouse.dy) || 1
  const ratio = Math.min(1, len / panelMaxDist)
  const offsetX = (mouse.dx / len) * char.maxEyeMove * ratio
  const offsetY = (mouse.dy / len) * char.maxEyeMove * ratio

  return {
    transform: `translate(${offsetX}px, ${offsetY}px)`,
    transformOrigin: 'center',
    transition: 'transform 0.06s linear',
  }
}

function getMouthStyle(char: Character) {
  if (!char.mouthWidth) return {}

  let smile = 7
  let translateX = '-50%'
  if (mode.value === 'HIDING') {
    smile = 2
    translateX = 'calc(-50% - 30px)'
  }

  return {
    top: `${char.mouthY}px`,
    width: `${char.mouthWidth}px`,
    height: `${smile}px`,
    background: char.color === 'orange' || char.color === 'yellow'
      ? '#1f2937'
      : '#ffffff',
    borderRadius: '0 0 50% 50% / 0 0 100% 100%',
    transform: `translateX(${translateX})`,
    transition: 'transform 0.3s ease-out',
  }
}

function handleMouseMove(e: MouseEvent) {
  if (!panelRef.value) return

  const rect = panelRef.value.getBoundingClientRect()
  const centerX = rect.left + rect.width / 2
  const centerY = rect.top + rect.height / 2

  mouse.dx = e.clientX - centerX
  mouse.dy = e.clientY - centerY
}

onMounted(() => {
  window.addEventListener('mousemove', handleMouseMove)
})

onBeforeUnmount(() => {
  window.removeEventListener('mousemove', handleMouseMove)
})
</script>

<style scoped>
.character-panel {
  position: relative;
  width: 520px;
  height: 500px;
}

.character-wrap {
  position: absolute;
}

.character-body {
  position: relative;
  transform-origin: bottom center;
  overflow: hidden;
}

.character-body.turning {
  filter: brightness(0.88);
}

.face-area {
  position: absolute;
  top: 16%;
  left: 0;
  width: 100%;
  height: 42%;
  overflow: hidden;
}

.eyes {
  position: absolute;
  top: 0;
  left: 5%;
  width: 90%;
  height: 100%;
}

.eye-group {
  position: relative;
}

.mouth {
  position: absolute;
  left: 50%;
}
</style>
