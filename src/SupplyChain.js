import React, { useState } from 'react'
import { useRive } from '@rive-app/react-canvas'
import "./SupplyChain.css"

const ANIMATION_SRC = `${process.env.PUBLIC_URL}/rive/supply-chain.riv`
const POSTER_SRC = `${process.env.PUBLIC_URL}/rive/supply-chain-poster.png`
const ARTBOARD = "Supply Chain"
const STATE_MACHINE = "State Machine 1"
const DESCRIPTION =
	"A medicine moves from raw material supplier to manufacturer, drug administrator, " +
	"distributor and pharmacy. Each handover adds a linked block to the blockchain, " +
	"until the medicine is verified from raw material to pharmacy."

const prefersReducedMotion = () =>
	typeof window.matchMedia === "function" &&
	window.matchMedia("(prefers-reduced-motion: reduce)").matches

function Animation({ onReady }) {
	const { RiveComponent } = useRive({
		src: ANIMATION_SRC,
		artboard: ARTBOARD,
		stateMachines: STATE_MACHINE,
		autoplay: true,
		onLoad: onReady,
		onLoadError: () => console.error(`Could not load ${ANIMATION_SRC}; showing the still image instead.`),
	})
	return <RiveComponent className="supply-chain_canvas" aria-hidden="true" />
}

// The poster is always underneath, so it covers loading, load failures and reduced motion.
function SupplyChain() {
	const [isReady, setIsReady] = useState(false)
	const [isStill] = useState(prefersReducedMotion)
	return (
		<div className="supply-chain" role="img" aria-label={DESCRIPTION}>
			{!isReady && <img className="supply-chain_poster" src={POSTER_SRC} alt="" />}
			{!isStill && <Animation onReady={() => setIsReady(true)} />}
		</div>
	)
}

export default SupplyChain
