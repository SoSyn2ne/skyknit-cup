import {
  sampleHeightBilinear,
  sampleNormal,
  unpackControlPixel,
} from './heightmapData'
import type {
  TerrainPresetId,
  TerrainRegionData,
  TerrainStylePackId,
} from './terrainTypes'

export type TerrainPropAssetId =
  | 'pine-1'
  | 'pine-3'
  | 'pine-snow'
  | 'common-tree'
  | 'birch-autumn'
  | 'dead-tree'
  | 'cactus'
  | 'bush'
  | 'rock-moss'
  | 'rock-plain'
  | 'polyhaven-rock'
  | 'polyhaven-volcanic-rock'
  | 'kaykit-trees-a-large'
  | 'kaykit-trees-a-medium'
  | 'kaykit-trees-a-small'
  | 'kaykit-trees-b-large'
  | 'kaykit-trees-b-medium'
  | 'kaykit-tree-a'
  | 'kaykit-tree-b'
  | 'kaykit-rock-a'
  | 'kaykit-rock-b'
  | 'kaykit-rock-c'
  | 'kaykit-rock-d'
  | 'kaykit-rock-e'
  | 'kaykit-flag-red'
  | 'kaykit-flag-yellow'

export type TerrainLandmarkAssetId =
  | 'windmill'
  | 'temple'
  | 'watchtower'
  | 'house'
  | 'kaykit-castle'
  | 'kaykit-windmill'
  | 'kaykit-church'
  | 'kaykit-tower-a'
  | 'kaykit-tower-b'
  | 'kaykit-home-a'
  | 'kaykit-home-b'
  | 'kaykit-tavern'
  | 'kaykit-market'
  | 'kaykit-well'

export interface TerrainScatterRule {
  readonly assetId: TerrainPropAssetId
  readonly targetCount: number
  readonly minHeight: number
  readonly maxHeight: number
  readonly maxSlope: number
  readonly minScale: number
  readonly maxScale: number
  readonly alignToNormal: number
  readonly sinkDepth: number
  readonly seed: number
}

export interface TerrainLandmarkSpec {
  readonly id: string
  readonly assetId: TerrainLandmarkAssetId
  readonly x: number
  readonly z: number
  readonly scale: number
  readonly rotationY: number
  readonly clearRadius: number
  readonly sinkDepth: number
}

export interface TerrainScatterPlacement {
  readonly assetId: TerrainPropAssetId
  readonly x: number
  readonly y: number
  readonly z: number
  readonly scale: number
  readonly rotationY: number
  readonly tiltX: number
  readonly tiltZ: number
  readonly sinkDepth: number
}

function mulberry32(seed: number): () => number {
  let a = seed >>> 0
  return () => {
    a = (a + 0x6d2b79f5) >>> 0
    let t = Math.imul(a ^ (a >>> 15), 1 | a)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

export function isTerrainHoleAt(
  region: TerrainRegionData,
  worldX: number,
  worldZ: number,
): boolean {
  const res = region.resolution
  const tx = Math.max(
    0,
    Math.min(res - 1, Math.round((worldX / region.worldSize + 0.5) * (res - 1))),
  )
  const tz = Math.max(
    0,
    Math.min(res - 1, Math.round((worldZ / region.worldSize + 0.5) * (res - 1))),
  )
  return unpackControlPixel(region.control, (tz * res + tx) * 4).hole
}

function getKaykitLandmarks(
  preset: TerrainPresetId,
): readonly TerrainLandmarkSpec[] {
  if (preset === 'wind-canyon') {
    return [
      {
        id: 'kaykit-canyon-mesa-sanctuary',
        assetId: 'kaykit-church',
        x: 12,
        z: -28,
        scale: 28,
        rotationY: 0.45,
        clearRadius: 24,
        sinkDepth: 2.2,
      },
      {
        id: 'kaykit-canyon-mesa-market',
        assetId: 'kaykit-market',
        x: -14,
        z: -36,
        scale: 18,
        rotationY: 0.95,
        clearRadius: 16,
        sinkDepth: 1.8,
      },
      {
        id: 'kaykit-canyon-rim-tower',
        assetId: 'kaykit-tower-b',
        x: 138,
        z: 18,
        scale: 24,
        rotationY: -0.75,
        clearRadius: 18,
        sinkDepth: 2.2,
      },
      {
        id: 'kaykit-canyon-west-windmill',
        assetId: 'kaykit-windmill',
        x: -112,
        z: -28,
        scale: 25,
        rotationY: 0.9,
        clearRadius: 22,
        sinkDepth: 2.0,
      },
    ]
  }

  if (preset === 'volcanic-caldera') {
    return [
      {
        id: 'kaykit-caldera-citadel',
        assetId: 'kaykit-castle',
        x: 0,
        z: 0,
        scale: 32,
        rotationY: 0.72,
        clearRadius: 26,
        sinkDepth: 2.4,
      },
      {
        id: 'kaykit-caldera-seal-chapel',
        assetId: 'kaykit-church',
        x: -24,
        z: 24,
        scale: 20,
        rotationY: 1.25,
        clearRadius: 16,
        sinkDepth: 2.0,
      },
      {
        id: 'kaykit-caldera-south-tower',
        assetId: 'kaykit-tower-a',
        x: -72,
        z: 126,
        scale: 23,
        rotationY: 0.4,
        clearRadius: 18,
        sinkDepth: 2.4,
      },
      {
        id: 'kaykit-caldera-east-tower',
        assetId: 'kaykit-tower-b',
        x: 145,
        z: 0,
        scale: 23,
        rotationY: -1.2,
        clearRadius: 18,
        sinkDepth: 2.4,
      },
    ]
  }

  // sky-highlands: unified KayKit sky-island hub village + northern citadel & watchtower
  return [
    {
      id: 'kaykit-hub-windmill',
      assetId: 'kaykit-windmill',
      x: -102,
      z: 142,
      scale: 26,
      rotationY: 0.65,
      clearRadius: 22,
      sinkDepth: 2.0,
    },
    {
      id: 'kaykit-hub-tavern',
      assetId: 'kaykit-tavern',
      x: -128,
      z: 168,
      scale: 20,
      rotationY: 1.15,
      clearRadius: 17,
      sinkDepth: 1.9,
    },
    {
      id: 'kaykit-hub-market',
      assetId: 'kaykit-market',
      x: -92,
      z: 172,
      scale: 18,
      rotationY: 0.35,
      clearRadius: 15,
      sinkDepth: 1.6,
    },
    {
      id: 'kaykit-hub-home-red',
      assetId: 'kaykit-home-a',
      x: -148,
      z: 146,
      scale: 17,
      rotationY: 1.55,
      clearRadius: 15,
      sinkDepth: 1.8,
    },
    {
      id: 'kaykit-hub-home-gold',
      assetId: 'kaykit-home-b',
      x: -76,
      z: 150,
      scale: 17,
      rotationY: -0.45,
      clearRadius: 15,
      sinkDepth: 1.8,
    },
    {
      id: 'kaykit-hub-well',
      assetId: 'kaykit-well',
      x: -110,
      z: 160,
      scale: 10,
      rotationY: 0.2,
      clearRadius: 10,
      sinkDepth: 1.2,
    },
    {
      id: 'kaykit-north-citadel',
      assetId: 'kaykit-castle',
      x: -88,
      z: -112,
      scale: 30,
      rotationY: 0.3,
      clearRadius: 25,
      sinkDepth: 2.2,
    },
    {
      id: 'kaykit-cliff-tower',
      assetId: 'kaykit-tower-a',
      x: -112,
      z: -84,
      scale: 22,
      rotationY: 0.85,
      clearRadius: 16,
      sinkDepth: 2.0,
    },
  ]
}

export function getPresetLandmarks(
  preset: TerrainPresetId,
  stylePack: TerrainStylePackId = 'kaykit',
): readonly TerrainLandmarkSpec[] {
  if (stylePack === 'kaykit') {
    return getKaykitLandmarks(preset)
  }

  if (preset === 'wind-canyon') {
    return [
      {
        id: 'canyon-mesa-temple',
        assetId: 'temple',
        x: 12,
        z: -28,
        scale: 25,
        rotationY: 0.45,
        clearRadius: 24,
        sinkDepth: 2.2,
      },
      {
        id: 'canyon-rim-tower',
        assetId: 'watchtower',
        x: 138,
        z: 18,
        scale: 20,
        rotationY: -0.75,
        clearRadius: 18,
        sinkDepth: 2.2,
      },
      {
        id: 'canyon-west-windmill',
        assetId: 'windmill',
        x: -112,
        z: -28,
        scale: 21,
        rotationY: 0.9,
        clearRadius: 22,
        sinkDepth: 2.0,
      },
    ]
  }

  if (preset === 'volcanic-caldera') {
    return [
      {
        id: 'caldera-heart-temple',
        assetId: 'temple',
        x: 0,
        z: 0,
        scale: 26,
        rotationY: 0.72,
        clearRadius: 24,
        sinkDepth: 2.2,
      },
      {
        id: 'caldera-south-tower',
        assetId: 'watchtower',
        x: -72,
        z: 126,
        scale: 20,
        rotationY: 0.4,
        clearRadius: 18,
        sinkDepth: 2.4,
      },
      {
        id: 'caldera-east-tower',
        assetId: 'watchtower',
        x: 145,
        z: 0,
        scale: 20,
        rotationY: -1.2,
        clearRadius: 18,
        sinkDepth: 2.4,
      },
    ]
  }

  // sky-highlands: riverside alpine hamlet + hill windmill + northern sanctuary
  return [
    {
      id: 'highlands-windmill',
      assetId: 'windmill',
      x: -102,
      z: 142,
      scale: 23,
      rotationY: 0.65,
      clearRadius: 22,
      sinkDepth: 2.0,
    },
    {
      id: 'highlands-cottage-a',
      assetId: 'house',
      x: -132,
      z: 174,
      scale: 16,
      rotationY: 1.15,
      clearRadius: 16,
      sinkDepth: 1.8,
    },
    {
      id: 'highlands-cottage-b',
      assetId: 'house',
      x: -88,
      z: 158,
      scale: 15,
      rotationY: 0.25,
      clearRadius: 15,
      sinkDepth: 1.8,
    },
    {
      id: 'highlands-valley-temple',
      assetId: 'temple',
      x: -88,
      z: -112,
      scale: 22,
      rotationY: 0.3,
      clearRadius: 22,
      sinkDepth: 2.0,
    },
    {
      id: 'highlands-cliff-tower',
      assetId: 'watchtower',
      x: -108,
      z: -86,
      scale: 19,
      rotationY: 0.85,
      clearRadius: 16,
      sinkDepth: 2.0,
    },
  ]
}

function getKaykitScatterRules(
  preset: TerrainPresetId,
): readonly TerrainScatterRule[] {
  if (preset === 'wind-canyon') {
    return [
      {
        assetId: 'kaykit-rock-b',
        targetCount: 44,
        minHeight: 7.5,
        maxHeight: 76,
        maxSlope: 0.38,
        minScale: 5.5,
        maxScale: 12.0,
        alignToNormal: 0.52,
        sinkDepth: 1.2,
        seed: 5101,
      },
      {
        assetId: 'kaykit-rock-c',
        targetCount: 38,
        minHeight: 8.0,
        maxHeight: 78,
        maxSlope: 0.38,
        minScale: 5.0,
        maxScale: 11.5,
        alignToNormal: 0.55,
        sinkDepth: 1.2,
        seed: 5202,
      },
      {
        assetId: 'kaykit-rock-d',
        targetCount: 28,
        minHeight: 12,
        maxHeight: 82,
        maxSlope: 0.4,
        minScale: 6.5,
        maxScale: 13.5,
        alignToNormal: 0.48,
        sinkDepth: 1.4,
        seed: 5303,
      },
      {
        assetId: 'kaykit-tree-b',
        targetCount: 28,
        minHeight: 7.5,
        maxHeight: 28,
        maxSlope: 0.22,
        minScale: 9.5,
        maxScale: 14.5,
        alignToNormal: 0.1,
        sinkDepth: 0.7,
        seed: 5404,
      },
      {
        assetId: 'kaykit-trees-b-medium',
        targetCount: 16,
        minHeight: 7.5,
        maxHeight: 24,
        maxSlope: 0.2,
        minScale: 11.5,
        maxScale: 17.0,
        alignToNormal: 0.08,
        sinkDepth: 0.9,
        seed: 5505,
      },
      {
        assetId: 'kaykit-flag-red',
        targetCount: 12,
        minHeight: 12,
        maxHeight: 68,
        maxSlope: 0.18,
        minScale: 6.5,
        maxScale: 9.0,
        alignToNormal: 0.04,
        sinkDepth: 0.4,
        seed: 5606,
      },
    ]
  }

  if (preset === 'volcanic-caldera') {
    return [
      {
        assetId: 'kaykit-rock-a',
        targetCount: 42,
        minHeight: 13,
        maxHeight: 142,
        maxSlope: 0.4,
        minScale: 5.5,
        maxScale: 12.5,
        alignToNormal: 0.55,
        sinkDepth: 1.3,
        seed: 8101,
      },
      {
        assetId: 'kaykit-rock-d',
        targetCount: 38,
        minHeight: 14,
        maxHeight: 145,
        maxSlope: 0.4,
        minScale: 6.5,
        maxScale: 13.5,
        alignToNormal: 0.58,
        sinkDepth: 1.4,
        seed: 8202,
      },
      {
        assetId: 'kaykit-rock-e',
        targetCount: 32,
        minHeight: 15,
        maxHeight: 145,
        maxSlope: 0.38,
        minScale: 6.0,
        maxScale: 13.0,
        alignToNormal: 0.55,
        sinkDepth: 1.3,
        seed: 8303,
      },
      {
        assetId: 'kaykit-rock-c',
        targetCount: 28,
        minHeight: 16,
        maxHeight: 138,
        maxSlope: 0.4,
        minScale: 5.5,
        maxScale: 12.0,
        alignToNormal: 0.55,
        sinkDepth: 1.3,
        seed: 8404,
      },
      {
        assetId: 'kaykit-flag-red',
        targetCount: 14,
        minHeight: 18,
        maxHeight: 96,
        maxSlope: 0.2,
        minScale: 7.0,
        maxScale: 10.0,
        alignToNormal: 0.04,
        sinkDepth: 0.4,
        seed: 8505,
      },
      {
        assetId: 'kaykit-flag-yellow',
        targetCount: 10,
        minHeight: 22,
        maxHeight: 102,
        maxSlope: 0.2,
        minScale: 6.5,
        maxScale: 9.5,
        alignToNormal: 0.04,
        sinkDepth: 0.4,
        seed: 8606,
      },
    ]
  }

  // sky-highlands: pure KayKit storybook pine & broad-leaf groves + clean faceted boulders + festival flags
  return [
    {
      assetId: 'kaykit-trees-a-large',
      targetCount: 44,
      minHeight: 12,
      maxHeight: 58,
      maxSlope: 0.24,
      minScale: 15,
      maxScale: 23,
      alignToNormal: 0.1,
      sinkDepth: 1.1,
      seed: 2101,
    },
    {
      assetId: 'kaykit-trees-a-medium',
      targetCount: 42,
      minHeight: 13,
      maxHeight: 68,
      maxSlope: 0.25,
      minScale: 13,
      maxScale: 20,
      alignToNormal: 0.1,
      sinkDepth: 1.0,
      seed: 2202,
    },
    {
      assetId: 'kaykit-trees-a-small',
      targetCount: 36,
      minHeight: 46,
      maxHeight: 86,
      maxSlope: 0.26,
      minScale: 11,
      maxScale: 17,
      alignToNormal: 0.12,
      sinkDepth: 0.9,
      seed: 2303,
    },
    {
      assetId: 'kaykit-trees-b-large',
      targetCount: 34,
      minHeight: 11.5,
      maxHeight: 44,
      maxSlope: 0.22,
      minScale: 14,
      maxScale: 21,
      alignToNormal: 0.08,
      sinkDepth: 1.0,
      seed: 2404,
    },
    {
      assetId: 'kaykit-trees-b-medium',
      targetCount: 28,
      minHeight: 12,
      maxHeight: 48,
      maxSlope: 0.22,
      minScale: 12,
      maxScale: 18,
      alignToNormal: 0.08,
      sinkDepth: 0.9,
      seed: 2505,
    },
    {
      assetId: 'kaykit-tree-a',
      targetCount: 32,
      minHeight: 11,
      maxHeight: 62,
      maxSlope: 0.25,
      minScale: 9,
      maxScale: 14.5,
      alignToNormal: 0.1,
      sinkDepth: 0.8,
      seed: 2606,
    },
    {
      assetId: 'kaykit-rock-a',
      targetCount: 38,
      minHeight: 9.5,
      maxHeight: 76,
      maxSlope: 0.38,
      minScale: 4.5,
      maxScale: 9.8,
      alignToNormal: 0.55,
      sinkDepth: 1.1,
      seed: 2707,
    },
    {
      assetId: 'kaykit-rock-c',
      targetCount: 30,
      minHeight: 10.5,
      maxHeight: 78,
      maxSlope: 0.38,
      minScale: 5.0,
      maxScale: 10.5,
      alignToNormal: 0.55,
      sinkDepth: 1.2,
      seed: 2808,
    },
    {
      assetId: 'kaykit-flag-yellow',
      targetCount: 12,
      minHeight: 12,
      maxHeight: 54,
      maxSlope: 0.18,
      minScale: 6.5,
      maxScale: 8.8,
      alignToNormal: 0.04,
      sinkDepth: 0.4,
      seed: 2909,
    },
  ]
}

export function getPresetScatterRules(
  preset: TerrainPresetId,
  stylePack: TerrainStylePackId = 'kaykit',
): readonly TerrainScatterRule[] {
  if (stylePack === 'kaykit') {
    return getKaykitScatterRules(preset)
  }

  const includePhotorealRocks = stylePack === 'mixed'

  if (preset === 'wind-canyon') {
    const base: TerrainScatterRule[] = [
      {
        assetId: 'cactus',
        targetCount: 55,
        minHeight: 8.5,
        maxHeight: 68,
        maxSlope: 0.24,
        minScale: 6.5,
        maxScale: 10.5,
        alignToNormal: 0.12,
        sinkDepth: 0.5,
        seed: 4101,
      },
      {
        assetId: 'dead-tree',
        targetCount: 30,
        minHeight: 14,
        maxHeight: 74,
        maxSlope: 0.24,
        minScale: 11,
        maxScale: 16.5,
        alignToNormal: 0.12,
        sinkDepth: 0.7,
        seed: 4202,
      },
      {
        assetId: 'rock-plain',
        targetCount: includePhotorealRocks ? 75 : 90,
        minHeight: 7.5,
        maxHeight: 78,
        maxSlope: 0.38,
        minScale: 4.5,
        maxScale: 11.5,
        alignToNormal: 0.55,
        sinkDepth: 1.2,
        seed: 4303,
      },
    ]
    if (includePhotorealRocks) {
      base.push({
        assetId: 'polyhaven-rock',
        targetCount: 10,
        minHeight: 8.5,
        maxHeight: 68,
        maxSlope: 0.34,
        minScale: 7.5,
        maxScale: 12.5,
        alignToNormal: 0.5,
        sinkDepth: 1.4,
        seed: 4404,
      })
    }
    return base
  }

  if (preset === 'volcanic-caldera') {
    const base: TerrainScatterRule[] = [
      {
        assetId: 'dead-tree',
        targetCount: 36,
        minHeight: 16,
        maxHeight: 88,
        maxSlope: 0.25,
        minScale: 10,
        maxScale: 16.5,
        alignToNormal: 0.14,
        sinkDepth: 0.8,
        seed: 7101,
      },
      {
        assetId: 'rock-plain',
        targetCount: includePhotorealRocks ? 75 : 92,
        minHeight: 13,
        maxHeight: 142,
        maxSlope: 0.4,
        minScale: 4.2,
        maxScale: 10.5,
        alignToNormal: 0.6,
        sinkDepth: 1.1,
        seed: 7303,
      },
      {
        assetId: 'rock-moss',
        targetCount: 22,
        minHeight: 15,
        maxHeight: 96,
        maxSlope: 0.36,
        minScale: 5.5,
        maxScale: 11.0,
        alignToNormal: 0.52,
        sinkDepth: 1.2,
        seed: 7404,
      },
    ]
    if (includePhotorealRocks) {
      base.push({
        assetId: 'polyhaven-volcanic-rock',
        targetCount: 12,
        minHeight: 14,
        maxHeight: 145,
        maxSlope: 0.38,
        minScale: 7.5,
        maxScale: 13.0,
        alignToNormal: 0.55,
        sinkDepth: 1.5,
        seed: 7202,
      })
    }
    return base
  }

  // sky-highlands: lush multi-tier Quaternius alpine ecosystem
  const base: TerrainScatterRule[] = [
    {
      assetId: 'pine-1',
      targetCount: 52,
      minHeight: 12,
      maxHeight: 58,
      maxSlope: 0.25,
      minScale: 13,
      maxScale: 21,
      alignToNormal: 0.1,
      sinkDepth: 1.0,
      seed: 1101,
    },
    {
      assetId: 'pine-3',
      targetCount: 38,
      minHeight: 13,
      maxHeight: 56,
      maxSlope: 0.25,
      minScale: 12,
      maxScale: 19,
      alignToNormal: 0.1,
      sinkDepth: 1.0,
      seed: 1202,
    },
    {
      assetId: 'pine-snow',
      targetCount: 36,
      minHeight: 50,
      maxHeight: 88,
      maxSlope: 0.26,
      minScale: 11,
      maxScale: 18,
      alignToNormal: 0.12,
      sinkDepth: 1.0,
      seed: 1303,
    },
    {
      assetId: 'common-tree',
      targetCount: 30,
      minHeight: 11.5,
      maxHeight: 44,
      maxSlope: 0.22,
      minScale: 11.5,
      maxScale: 17.5,
      alignToNormal: 0.08,
      sinkDepth: 0.9,
      seed: 1404,
    },
    {
      assetId: 'birch-autumn',
      targetCount: 24,
      minHeight: 12.5,
      maxHeight: 46,
      maxSlope: 0.22,
      minScale: 11,
      maxScale: 16.5,
      alignToNormal: 0.08,
      sinkDepth: 0.9,
      seed: 1505,
    },
    {
      assetId: 'bush',
      targetCount: 55,
      minHeight: 10.5,
      maxHeight: 46,
      maxSlope: 0.26,
      minScale: 4.2,
      maxScale: 7.2,
      alignToNormal: 0.3,
      sinkDepth: 0.5,
      seed: 1606,
    },
    {
      assetId: 'rock-moss',
      targetCount: includePhotorealRocks ? 55 : 68,
      minHeight: 9.5,
      maxHeight: 74,
      maxSlope: 0.38,
      minScale: 4.0,
      maxScale: 9.5,
      alignToNormal: 0.55,
      sinkDepth: 1.1,
      seed: 1707,
    },
  ]

  if (includePhotorealRocks) {
    base.push({
      assetId: 'polyhaven-rock',
      targetCount: 8,
      minHeight: 10.5,
      maxHeight: 74,
      maxSlope: 0.34,
      minScale: 7.0,
      maxScale: 11.5,
      alignToNormal: 0.5,
      sinkDepth: 1.4,
      seed: 1808,
    })
  }

  return base
}

export function generateTerrainScatter(
  region: TerrainRegionData,
  rules: readonly TerrainScatterRule[],
  landmarks: readonly TerrainLandmarkSpec[],
  heightScale = 1,
): TerrainScatterPlacement[] {
  const placements: TerrainScatterPlacement[] = []
  const span = region.worldSize * 0.42

  for (const rule of rules) {
    const rand = mulberry32(rule.seed)
    const maxAttempts = rule.targetCount * 18
    let placed = 0

    for (
      let attempt = 0;
      attempt < maxAttempts && placed < rule.targetCount;
      attempt += 1
    ) {
      const x = (rand() * 2 - 1) * span
      const z = (rand() * 2 - 1) * span

      if (isTerrainHoleAt(region, x, z)) {
        continue
      }

      const y = sampleHeightBilinear(region, x, z, heightScale)
      if (y < rule.minHeight * heightScale || y > rule.maxHeight * heightScale) {
        continue
      }

      const normal = sampleNormal(region, x, z, heightScale)
      const slope = 1 - normal.y
      if (slope > rule.maxSlope) {
        continue
      }

      let blockedByLandmark = false
      for (const lm of landmarks) {
        if (Math.hypot(x - lm.x, z - lm.z) < lm.clearRadius) {
          blockedByLandmark = true
          break
        }
      }
      if (blockedByLandmark) {
        continue
      }

      const scale = rule.minScale + rand() * (rule.maxScale - rule.minScale)
      const rotationY = rand() * Math.PI * 2
      const tiltX = normal.z * rule.alignToNormal
      const tiltZ = -normal.x * rule.alignToNormal

      placements.push({
        assetId: rule.assetId,
        x,
        y: y - rule.sinkDepth,
        z,
        scale,
        rotationY,
        tiltX,
        tiltZ,
        sinkDepth: rule.sinkDepth,
      })
      placed += 1
    }
  }

  return placements
}

export function resnapScatterPlacements(
  region: TerrainRegionData,
  placements: readonly TerrainScatterPlacement[],
  heightScale = 1,
): TerrainScatterPlacement[] {
  const updated: TerrainScatterPlacement[] = []
  for (const item of placements) {
    if (isTerrainHoleAt(region, item.x, item.z)) {
      continue
    }
    const y = sampleHeightBilinear(region, item.x, item.z, heightScale)
    updated.push({
      ...item,
      y: y - item.sinkDepth,
    })
  }
  return updated
}
