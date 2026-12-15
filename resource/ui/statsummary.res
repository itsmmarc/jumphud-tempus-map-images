// jumphud's loading screen, with the map's picture over the whole screen when the add-on has one (materials/vgui/maps/).
// Only the changes are here: the rest comes from jumphud's own file. The add-on's folder sorts before jumphud's, so the game
// reads this file instead of jumphud's, and the #base below reaches jumphud's through tf/custom/ (so jumphud's folder must
// be named "jumphud"). The game only reads it because the add-on has an info.vdf with "ui_version".
// A map without a picture hides MapImage (CTFStatsSummaryPanel::OnMapLoad), and jumphud's own background shows through.
#base "../../../jumphud/resource/ui/statsummary.res"

"Resource/UI/StatSummary.res"
{
	"MapInfo"
	{
		"ZPos"										"3"		// above jumphud's CustomBackground (2), under the map name labels (40, 50)

		"MapImage"
		{
			"XPos"									"0"
			"YPos"									"0"
			"Wide"									"f0"
			"Tall"									"f0"
			"ProportionalToParent"					"1"
		}
		// the game shows these with the map info; jumphud hid them under its background, so move them off screen
		"ContributedLabel"
		{
			"XPos"									"9999"
		}
		"InfoBG"
		{
			"XPos"									"9999"
		}
		"Title"		// the leaderboard rows the game adds are placed under it, so they go off screen too
		{
			"XPos"									"9999"
		}
		"MapAuthors"
		{
			"XPos"									"9999"
		}
		"MapLeaderboardTitle"
		{
			"XPos"									"9999"
		}
	}
}
