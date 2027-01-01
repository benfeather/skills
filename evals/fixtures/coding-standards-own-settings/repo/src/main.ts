import { defaults } from './settings.ts'

const settings = defaults

process.stdout.write(`${settings.secondsPerSlide} s a slide, brightness ${settings.brightness}\n`)
