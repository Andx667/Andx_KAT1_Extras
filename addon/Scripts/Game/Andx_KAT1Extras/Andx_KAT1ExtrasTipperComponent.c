enum Andx_EKAT1ExtrasTip
{
	NONE,
	REAR,
	LEFT,
	RIGHT
}

[ComponentEditorProps(category: "Andx/KAT1 Extras", description: "Bed that tips to the rear and to both sides, worked by the driver")]
class Andx_KAT1ExtrasTipperComponentClass : ScriptComponentClass
{
}

//! The server decides which way the bed tips and whether it moves. Every computer moves it at the same pace and sets the signals of
//! bed and cylinder from it; the server's position corrects the others with every change.
class Andx_KAT1ExtrasTipperComponent : ScriptComponent
{
	[Attribute("15", desc: "Seconds from resting to the full angle, to the rear")]
	protected float m_fTimeRear;

	[Attribute("12", desc: "Seconds from resting to the full angle, to a side")]
	protected float m_fTimeSide;

	[Attribute("", UIWidgets.Auto, desc: "Turn of the cylinder on the way to the rear, equal steps, 0 to 1")]
	protected ref array<float> m_aTurnRear;

	[Attribute("", UIWidgets.Auto, desc: "Stroke of the cylinder on the way to the rear, equal steps, 0 to 1")]
	protected ref array<float> m_aStrokeRear;

	[Attribute("", UIWidgets.Auto, desc: "Turn of the cylinder on the way to a side, equal steps, 0 to 1")]
	protected ref array<float> m_aTurnSide;

	[Attribute("", UIWidgets.Auto, desc: "Stroke of the cylinder on the way to a side, equal steps, 0 to 1")]
	protected ref array<float> m_aStrokeSide;

	static const string BOARD_LEFT = "KAT1Extras_Side_L";
	static const string BOARD_RIGHT = "KAT1Extras_Side_R";

	protected static const string SIGNAL_BED = "KAT1Extras_Tip_";
	protected static const string SIGNAL_TURN = "KAT1Extras_CylTurn_";
	protected static const string SIGNAL_STROKE = "KAT1Extras_CylStroke";
	protected static const ref array<string> WAYS = {"", "Rear", "Left", "Right"};
	protected static const float BOARD_TIME = 1.3; // s, until a side board is down
	protected static const float MAX_SPEED = 3; // m/s, faster: the bed comes down by itself
	protected static const float MAX_ERROR = 0.04; // of the way, a client further off than this jumps

	[RplProp(onRplName: "OnChanged")]
	protected Andx_EKAT1ExtrasTip m_eWay;

	[RplProp(onRplName: "OnChanged")]
	protected int m_iMove; // 1 up, -1 down, 0 stands still

	[RplProp(onRplName: "OnChanged")]
	protected float m_fServerPosition; // when the bed last started or stopped

	protected float m_fPosition; // 0 rests on the frame, 1 full angle
	protected float m_fShown = -1;
	protected Andx_EKAT1ExtrasTip m_eShownWay;
	protected float m_fWait; // server: seconds until the board is out of the way
	protected bool m_bBoardOpened; // server: the board was opened for tipping and closes again
	protected SignalsManagerComponent m_Signals;

	//------------------------------------------------------------------------------------------------
	static Andx_KAT1ExtrasTipperComponent Get(IEntity vehicle)
	{
		if (!vehicle)
			return null;

		return Andx_KAT1ExtrasTipperComponent.Cast(vehicle.GetRootParent().FindComponent(Andx_KAT1ExtrasTipperComponent));
	}

	//------------------------------------------------------------------------------------------------
	Andx_EKAT1ExtrasTip GetWay()
	{
		return m_eWay;
	}

	//------------------------------------------------------------------------------------------------
	float GetPosition()
	{
		return m_fPosition;
	}

	//------------------------------------------------------------------------------------------------
	bool IsMoving()
	{
		return m_iMove != 0;
	}

	//------------------------------------------------------------------------------------------------
	//! The pump runs with the engine. Coming down needs no pressure
	static bool IsEngineOn(IEntity vehicle)
	{
		VehicleControllerComponent controller = VehicleControllerComponent.Cast(vehicle.GetRootParent().FindComponent(VehicleControllerComponent));
		return controller && controller.IsEngineOn();
	}

	//------------------------------------------------------------------------------------------------
	protected static string GetBoard(Andx_EKAT1ExtrasTip way)
	{
		if (way == Andx_EKAT1ExtrasTip.LEFT)
			return BOARD_LEFT;

		if (way == Andx_EKAT1ExtrasTip.RIGHT)
			return BOARD_RIGHT;

		return string.Empty;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: raises the bed, further if it stands half way. The board of that side goes down before
	void Raise(Andx_EKAT1ExtrasTip way)
	{
		IEntity owner = GetOwner();
		if (!Replication.IsServer() || way == Andx_EKAT1ExtrasTip.NONE || m_eWay != Andx_EKAT1ExtrasTip.NONE && m_eWay != way)
			return;

		if (!IsEngineOn(owner) || !Andx_CoreVehicle.IsStanding(owner) || Andx_CoreVehicle.IsWreck(owner))
			return;

		if (m_eWay == Andx_EKAT1ExtrasTip.NONE)
		{
			string board = GetBoard(way);
			m_bBoardOpened = !board.IsEmpty() && !Andx_CoreSignalsComponent.IsOn(owner, board);
			if (m_bBoardOpened)
			{
				Andx_CoreSignalsComponent.Set(owner, board, 1);
				m_fWait = BOARD_TIME;
				Order(way, 0);
			}
		}

		if (m_fWait <= 0)
			Order(way, 1);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void Lower()
	{
		if (!Replication.IsServer() || m_eWay == Andx_EKAT1ExtrasTip.NONE)
			return;

		m_fWait = 0;
		Order(m_eWay, -1);
	}

	//------------------------------------------------------------------------------------------------
	//! Server
	void Stop()
	{
		if (Replication.IsServer() && m_iMove != 0)
			Order(m_eWay, 0);
	}

	//------------------------------------------------------------------------------------------------
	//! Server, for saved games
	void Restore(Andx_EKAT1ExtrasTip way, float position, bool boardOpened)
	{
		if (!Replication.IsServer())
			return;

		m_fPosition = Math.Clamp(position, 0, 1);
		m_bBoardOpened = boardOpened;
		if (way != Andx_EKAT1ExtrasTip.NONE && !GetBoard(way).IsEmpty())
			Andx_CoreSignalsComponent.Set(GetOwner(), GetBoard(way), 1);

		Order(way, 0);
	}

	//------------------------------------------------------------------------------------------------
	bool WasBoardOpened()
	{
		return m_bBoardOpened;
	}

	//------------------------------------------------------------------------------------------------
	protected void Order(Andx_EKAT1ExtrasTip way, int move)
	{
		m_eWay = way;
		m_iMove = move;
		m_fServerPosition = m_fPosition;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	protected void OnChanged()
	{
		if (m_iMove == 0 || Math.AbsFloat(m_fPosition - m_fServerPosition) > MAX_ERROR)
			m_fPosition = m_fServerPosition;
	}

	//------------------------------------------------------------------------------------------------
	protected static float Along(notnull array<float> steps, float position)
	{
		int last = steps.Count() - 1;
		if (last < 1)
			return 0;

		int i = Math.ClampInt(Math.Floor(position * last), 0, last - 1);
		return Math.Lerp(steps[i], steps[i + 1], position * last - i);
	}

	//------------------------------------------------------------------------------------------------
	protected void SetSignal(string signalName, float value)
	{
		m_Signals.SetSignalValue(m_Signals.AddOrFindSignal(signalName), value);
	}

	//------------------------------------------------------------------------------------------------
	protected void Show()
	{
		if (m_fShown == m_fPosition && m_eShownWay == m_eWay)
			return;

		m_fShown = m_fPosition;
		m_eShownWay = m_eWay;
		bool rear = m_eWay == Andx_EKAT1ExtrasTip.REAR;
		float turn = 0;
		float stroke = 0;
		if (m_eWay != Andx_EKAT1ExtrasTip.NONE)
		{
			if (rear)
			{
				turn = Along(m_aTurnRear, m_fPosition);
				stroke = Along(m_aStrokeRear, m_fPosition);
			}
			else
			{
				turn = Along(m_aTurnSide, m_fPosition);
				stroke = Along(m_aStrokeSide, m_fPosition);
			}
		}

		for (int i = 1; i < WAYS.Count(); i++)
		{
			float on = 0;
			if (i == m_eWay)
				on = 1;

			SetSignal(SIGNAL_BED + WAYS[i], m_fPosition * on);
			SetSignal(SIGNAL_TURN + WAYS[i], turn * on);
		}

		SetSignal(SIGNAL_STROKE, stroke);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: what ends a movement
	protected void Watch(IEntity owner)
	{
		if (m_eWay == Andx_EKAT1ExtrasTip.NONE)
			return;

		if (m_iMove > 0 && (m_fPosition >= 1 || !IsEngineOn(owner)))
			Order(m_eWay, 0);

		Physics physics = owner.GetPhysics();
		if (m_iMove >= 0 && physics && physics.GetVelocity().Length() > MAX_SPEED)
			Lower();

		if (m_iMove >= 0 || m_fPosition > 0)
			return;

		if (m_bBoardOpened)
			Andx_CoreSignalsComponent.Set(owner, GetBoard(m_eWay), 0);

		m_bBoardOpened = false;
		Order(Andx_EKAT1ExtrasTip.NONE, 0);
	}

	//------------------------------------------------------------------------------------------------
	//! By timer, not EOnFrame: the engine does not call that on clients for vehicles they do not simulate
	protected void Tick(IEntity owner)
	{
		if (!owner || Andx_CoreVehicle.IsWreck(owner))
			return;

		if (m_eWay != Andx_EKAT1ExtrasTip.NONE)
		{
			float seconds = owner.GetWorld().GetTimeSlice();
			if (m_fWait > 0)
			{
				m_fWait -= seconds;
				if (m_fWait <= 0)
					Order(m_eWay, 1);
			}
			else
			{
				float time = m_fTimeSide;
				if (m_eWay == Andx_EKAT1ExtrasTip.REAR)
					time = m_fTimeRear;

				m_fPosition = Math.Clamp(m_fPosition + m_iMove * seconds / time, 0, 1);
			}

			if (Replication.IsServer())
				Watch(owner);
		}

		Show();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode())
			return;

		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (m_Signals)
			GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}
}
