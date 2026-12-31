enum Andx_EKAT1ExtrasTipSwitch
{
	REAR = 1, // the first three as in Andx_EKAT1ExtrasTip
	LEFT,
	RIGHT,
	LOWER,
	STOP
}

//! Switches of the tipping bed on the dashboard, for the driver
class Andx_KAT1ExtrasTipAction : ScriptedUserAction
{
	[Attribute("1", UIWidgets.ComboBox, enums: ParamEnumArray.FromEnum(Andx_EKAT1ExtrasTipSwitch))]
	protected Andx_EKAT1ExtrasTipSwitch m_eSwitch;

	protected static const ref array<string> NAMES = {"", "Tip bed to the rear", "Tip bed to the left", "Tip bed to the right", "Lower bed", "Stop bed"};

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		IEntity owner = GetOwner();
		Andx_KAT1ExtrasTipperComponent tipper = Andx_KAT1ExtrasTipperComponent.Get(owner);
		if (!tipper || !Andx_CoreVehicle.IsDriver(user, owner) || Andx_CoreVehicle.IsWreck(owner))
			return false;

		if (m_eSwitch == Andx_EKAT1ExtrasTipSwitch.STOP)
			return tipper.IsMoving();

		if (tipper.IsMoving())
			return false;

		if (m_eSwitch == Andx_EKAT1ExtrasTipSwitch.LOWER)
			return tipper.GetWay() != Andx_EKAT1ExtrasTip.NONE;

		return tipper.GetWay() == Andx_EKAT1ExtrasTip.NONE || tipper.GetWay() == m_eSwitch && tipper.GetPosition() < 1;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (m_eSwitch >= Andx_EKAT1ExtrasTipSwitch.LOWER)
			return true;

		if (!Andx_CoreVehicle.IsStanding(GetOwner().GetRootParent()))
		{
			SetCannotPerformReason("Stop the vehicle first");
			return false;
		}

		if (Andx_KAT1ExtrasTipperComponent.IsEngineOn(GetOwner()))
			return true;

		SetCannotPerformReason("Start the engine first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_KAT1ExtrasTipperComponent tipper = Andx_KAT1ExtrasTipperComponent.Get(pOwnerEntity);
		if (!tipper || !Replication.IsServer() || !CanBeShownScript(pUserEntity))
			return;

		if (m_eSwitch == Andx_EKAT1ExtrasTipSwitch.STOP)
			tipper.Stop();
		else if (m_eSwitch == Andx_EKAT1ExtrasTipSwitch.LOWER)
			tipper.Lower();
		else
			tipper.Raise(m_eSwitch);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		outName = NAMES[m_eSwitch];
		return true;
	}
}

//! Side board of the tipping bed, only while the bed rests
class Andx_KAT1ExtrasBoardAction : Andx_KAT1SignalAction
{
	//------------------------------------------------------------------------------------------------
	protected bool IsBedDown()
	{
		Andx_KAT1ExtrasTipperComponent tipper = Andx_KAT1ExtrasTipperComponent.Get(GetOwner());
		return !tipper || tipper.GetWay() == Andx_EKAT1ExtrasTip.NONE;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return IsBedDown() && super.CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	//! Checks again: the driver may have raised the bed meanwhile
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (IsBedDown())
			super.PerformAction(pOwnerEntity, pUserEntity);
	}
}

//! Saved games: where the bed stands
class Andx_KAT1ExtrasTipperComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_KAT1ExtrasTipperComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_KAT1ExtrasTipperComponent tipper = Andx_KAT1ExtrasTipperComponent.Cast(component);
		int way = tipper.GetWay();
		float position = tipper.GetPosition();
		bool board = tipper.WasBoardOpened();
		context.WriteValue("version", 1);
		context.WriteValue("way", way);
		context.WriteValue("position", position);
		context.WriteValue("boardOpened", board);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		int version, way;
		float position;
		bool board;
		context.ReadValue("version", version);
		if (context.ReadValue("way", way) && context.ReadValue("position", position) && context.ReadValue("boardOpened", board))
			Andx_KAT1ExtrasTipperComponent.Cast(component).Restore(way, position, board);

		return true;
	}
}
